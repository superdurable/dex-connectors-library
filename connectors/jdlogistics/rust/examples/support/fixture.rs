// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_jdlogistics::Client;
use serde_json::{Value, json};
use std::{error::Error, io::Write, sync::Arc, thread, time::Duration};
use tiny_http::{Response, Server, StatusCode};

pub fn found() -> Value {
    let fixture: Value =
        serde_json::from_str(include_str!("../../tests/support/scenarios.json")).unwrap();
    fixture["scenarios"]
        .as_array()
        .unwrap()
        .iter()
        .find(|scenario| scenario["name"] == "queryWaybillTrace-found")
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
            "connectorId":"jdlogistics","connectionName":"jdlogistics","provider":"jdlogistics",
            "modulePath":"github.com/superdurable/dex-connectors-library/connectors/jdlogistics/go",
            "configuration":{"baseUrl":format!("http://{}",listener.server_addr()),"timeout":0,"maxResponseBytes":0},
            "credentials":{"appKey": "app123", "appSecret": "secretKey", "accessToken": "token123", "customerCode": "010K123"}
        }]});
        settings.write_all(&serde_json::to_vec(&config)?)?;
        let exchange = scenario["exchanges"][0].clone();
        let server = thread::spawn(move || {
            for attempt in 1..=2 {
                let req = listener
                    .recv_timeout(Duration::from_secs(40))
                    .unwrap()
                    .expect("provider request");
                assert_eq!(req.method().as_str(), exchange["method"].as_str().unwrap());
                assert_eq!(
                    req.url().split('?').next().unwrap(),
                    exchange["path"].as_str().unwrap()
                );
                let body = exchange["body"].as_str().unwrap();
                let status = if attempt == 1 { 503 } else { 200 };
                req.respond(
                    Response::from_string(body.to_string()).with_status_code(StatusCode(status)),
                )
                .unwrap();
            }
        });
        Ok(Self { settings, server })
    }
    pub fn client(&self) -> Result<Arc<Client>, Box<dyn Error>> {
        let project =
            dex_connectors_sdk::projectconfig::load_dex_web_project(self.settings.path())?;
        Ok(Arc::new(Client::from_project(&project, "jdlogistics")?))
    }
    pub fn verify(self) {
        self.server.join().expect("JDLogistics provider assertions");
    }
}
