// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_mailgun::Client;
use serde_json::json;
use std::{error::Error, io::Write, sync::Arc, thread, time::Duration};
use tiny_http::{Response, Server, StatusCode};

pub struct MailgunApi {
    pub scenario: serde_json::Value,
    settings: tempfile::NamedTempFile,
    server: thread::JoinHandle<()>,
}
impl MailgunApi {
    pub fn start(operation: &'static str) -> Result<Self, Box<dyn Error>> {
        let listener = Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
        let mut settings = tempfile::NamedTempFile::new()?;
        let config = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"mailgun","connectionName":"mailgun","provider":"mailgun",
            "modulePath":"github.com/superdurable/dex-connectors-library/connectors/mailgun/go",
            "configuration":{"baseUrl":format!("http://{}",listener.server_addr()),"timeout":0,"maxResponseBytes":0},
            "credentials":{"api_key":"test-key-123"}
        }]});
        settings.write_all(&serde_json::to_vec(&config)?)?;
        let fixtures: serde_json::Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json"))?;
        let scenario = fixtures["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|row| row["name"] == operation)
            .unwrap()
            .clone();
        let exchanges = scenario["exchanges"].as_array().unwrap().clone();
        let server = thread::spawn(move || {
            for exchange in exchanges {
                let mut request = listener
                    .recv_timeout(Duration::from_secs(40))
                    .unwrap()
                    .expect("Mailgun API request");
                assert_eq!(request.method().as_str(), exchange["method"]);
                assert!(
                    request
                        .headers()
                        .iter()
                        .any(|h| h.field.equiv("Authorization")
                            && h.value.as_str() == "Basic YXBpOnRlc3Qta2V5LTEyMw==")
                );
                if let Some(expected) = exchange.get("requestBody") {
                    let content_type = request
                        .headers()
                        .iter()
                        .find(|h| h.field.equiv("Content-Type"))
                        .unwrap()
                        .value
                        .to_string();
                    let mut bytes = Vec::new();
                    request.as_reader().read_to_end(&mut bytes).unwrap();
                    multipart_form::assert_parts(&content_type, &bytes, &expected["$multipart"]);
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
        Ok(Arc::new(Client::from_project(&project, "mailgun")?))
    }
    pub fn verify(self) {
        self.server.join().expect("Mailgun provider assertions");
    }
}

#[path = "../../tests/support/multipart_form.rs"]
mod multipart_form;
