// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_customerio::Client;
use serde_json::json;
use std::{error::Error, io::Write, sync::Arc, thread, time::Duration};
use tiny_http::{Response, Server, StatusCode};

pub struct AppApi {
    pub scenario: serde_json::Value,
    settings: tempfile::NamedTempFile,
    server: thread::JoinHandle<()>,
}
impl AppApi {
    pub fn start(operation: &'static str) -> Result<Self, Box<dyn Error>> {
        let listener = Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
        let mut settings = tempfile::NamedTempFile::new()?;
        let config = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"customerio","connectionName":"customerio","provider":"customerio",
            "modulePath":"github.com/superdurable/dex-connectors-library/connectors/customerio/go",
            "configuration":{"baseUrl":format!("http://{}",listener.server_addr()),"timeout":0,"maxResponseBytes":0},
            "credentials":{"privateKey":"sample-customerio-private-key"}
        }]});
        settings.write_all(&serde_json::to_vec(&config)?)?;
        let fixtures: serde_json::Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json"))?;
        let scenario = fixtures["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|s| s["name"] == format!("{operation}-found"))
            .unwrap()
            .clone();
        let exchange = scenario["exchanges"][0].clone();
        let server = thread::spawn(move || {
            for attempt in 1..=2 {
                let request = listener
                    .recv_timeout(Duration::from_secs(40))
                    .unwrap()
                    .expect("App API request");
                assert_eq!(request.method().as_str(), "GET");
                assert!(
                    request
                        .headers()
                        .iter()
                        .any(|h| h.field.equiv("Authorization")
                            && h.value.as_str() == "Bearer sample-customerio-private-key")
                );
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
                let status = if attempt == 1 { 503 } else { 200 };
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
        Ok(Arc::new(Client::from_project(&project, "customerio")?))
    }
    pub fn verify(self) {
        self.server.join().expect("Customerio provider assertions");
    }
}
