// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_kuaidibird::Client;
use serde_json::{Value, json};
use std::{error::Error, io::Write, sync::Arc, thread, time::Duration};
use tiny_http::{Response, Server, StatusCode};

pub fn scenario_named(name: &str) -> Value {
    let fixture: Value =
        serde_json::from_str(include_str!("../../tests/support/scenarios.json")).unwrap();
    fixture["scenarios"]
        .as_array()
        .unwrap()
        .iter()
        .find(|scenario| scenario["name"] == name)
        .unwrap()
        .clone()
}

pub struct TrackingApi {
    settings: tempfile::NamedTempFile,
    server: thread::JoinHandle<()>,
}
impl TrackingApi {
    pub fn start(scenario: &Value) -> Result<Self, Box<dyn Error>> {
        let listener = Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
        let mut settings = tempfile::NamedTempFile::new()?;
        let config = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"kuaidibird","connectionName":"kuaidibird","provider":"kuaidibird",
            "modulePath":"github.com/superdurable/dex-connectors-library/connectors/kuaidibird/go",
            "configuration":{"baseUrl":format!("http://{}",listener.server_addr()),"timeout":0,"maxResponseBytes":0},
            "credentials":{"business_id": "1237100", "api_key": "test-api-key"}
        }]});
        settings.write_all(&serde_json::to_vec(&config)?)?;
        let exchange = scenario["exchanges"][0].clone();
        let server = thread::spawn(move || {
            for attempt in 1..=2 {
                let mut req = listener
                    .recv_timeout(Duration::from_secs(40))
                    .unwrap()
                    .expect("provider request");
                assert_eq!(req.method().as_str(), exchange["method"].as_str().unwrap());
                assert_eq!(
                    req.url().split('?').next().unwrap(),
                    exchange["path"].as_str().unwrap()
                );
                let mut bytes = Vec::new();
                req.as_reader().read_to_end(&mut bytes).unwrap();
                let mut fields = std::collections::BTreeMap::<String, Vec<String>>::new();
                for (key, value) in form_urlencoded::parse(&bytes) {
                    fields
                        .entry(key.into_owned())
                        .or_default()
                        .push(value.into_owned());
                }
                assert_eq!(json!(fields), exchange["form"]);
                let body = exchange["body"].as_str().unwrap();
                let status = if attempt == 1 { 503 } else { 200 };
                req.respond({
                    let response = Response::from_string(body.to_string())
                        .with_status_code(StatusCode(status));
                    if status == 503 {
                        response.with_header("Retry-After: 1".parse::<tiny_http::Header>().unwrap())
                    } else {
                        response
                    }
                })
                .unwrap();
            }
        });
        Ok(Self { settings, server })
    }
    pub fn client(&self) -> Result<Arc<Client>, Box<dyn Error>> {
        let project =
            dex_connectors_sdk::projectconfig::load_dex_web_project(self.settings.path())?;
        Ok(Arc::new(Client::from_project(&project, "kuaidibird")?))
    }
    pub fn verify(self) {
        self.server.join().expect("KuaidiBird provider assertions");
    }
}
