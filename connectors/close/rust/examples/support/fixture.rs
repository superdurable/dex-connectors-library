// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_close::Client;
use serde_json::json;
use std::{error::Error, io::Write, sync::Arc, thread, time::Duration};
use tiny_http::{Response, Server, StatusCode};

pub struct RecordApi {
    pub scenario: serde_json::Value,
    settings: tempfile::NamedTempFile,
    server: thread::JoinHandle<()>,
}
impl RecordApi {
    pub fn start(operation: &'static str) -> Result<Self, Box<dyn Error>> {
        let listener = Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
        let mut settings = tempfile::NamedTempFile::new()?;
        let config = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"close","connectionName":"close","provider":"close",
            "modulePath":"github.com/superdurable/dex-connectors-library/connectors/close/go",
            "configuration":{"baseUrl":format!("http://{}/api/v1",listener.server_addr()),"timeout":0,"maxResponseBytes":0},
            "credentials":{"api_key":"test-secret-key"}
        }]});
        settings.write_all(&serde_json::to_vec(&config)?)?;
        let fixtures: serde_json::Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json"))?;
        let scenario = fixtures["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|s| {
                if operation.starts_with("send") {
                    s["name"] == format!("{operation}-read-after-unknown-sent")
                } else if operation.starts_with("create") || operation == "logCall" {
                    s["name"] == format!("{operation}-resend-after-unknown")
                } else if operation.starts_with("update") {
                    s["name"] == format!("{operation}-confirm-partial-update")
                } else if operation.starts_with("delete") {
                    s["name"] == format!("{operation}-confirm-after-unknown-and-404")
                } else {
                    s["operation"] == operation
                        && matches!(s["expected"]["branch"].as_str(), Some("found" | "listed"))
                }
            })
            .unwrap()
            .clone();
        let mut exchanges = scenario["exchanges"].as_array().unwrap().clone();
        if exchanges.len() == 1 {
            let mut unavailable = exchanges[0].clone();
            unavailable["status"] = json!(503);
            exchanges.insert(0, unavailable);
        }
        let server = thread::spawn(move || {
            for exchange in exchanges {
                let mut request = listener
                    .recv_timeout(Duration::from_secs(40))
                    .unwrap()
                    .expect("Close API request");
                assert_eq!(request.method().as_str(), exchange["method"]);
                assert!(
                    request
                        .headers()
                        .iter()
                        .any(|h| h.field.equiv("Authorization")
                            && h.value.as_str() == "Basic dGVzdC1zZWNyZXQta2V5Og==")
                );
                if let Some(expected) = exchange.get("requestBody") {
                    assert!(
                        request
                            .headers()
                            .iter()
                            .any(|h| h.field.equiv("Content-Type")
                                && h.value.as_str() == "application/json")
                    );
                    let actual: serde_json::Value =
                        serde_json::from_reader(request.as_reader()).unwrap();
                    assert_eq!(&actual, expected);
                }
                let (path, query) = request.url().split_once('?').unwrap_or((request.url(), ""));
                assert_eq!(path, exchange["path"]);
                let mut values = std::collections::BTreeMap::<String, Vec<String>>::new();
                for (k, v) in form_urlencoded::parse(query.as_bytes()) {
                    values
                        .entry(k.into_owned())
                        .or_default()
                        .push(v.into_owned());
                }
                assert_eq!(
                    json!(values),
                    exchange.get("query").cloned().unwrap_or_else(|| json!({}))
                );
                let status = u16::try_from(exchange["status"].as_u64().unwrap()).unwrap();
                request
                    .respond(
                        Response::from_string(exchange["body"].as_str().unwrap())
                            .with_status_code(StatusCode(status)),
                    )
                    .unwrap();
            }
        });
        Ok(Self {
            scenario,
            settings,
            server,
        })
    }
    pub fn client(&self) -> Result<Arc<Client>, Box<dyn Error>> {
        let project =
            dex_connectors_sdk::projectconfig::load_dex_web_project(self.settings.path())?;
        Ok(Arc::new(Client::from_project(&project, "close")?))
    }
    pub fn verify(self) {
        self.server.join().expect("Close provider assertions");
    }
}
