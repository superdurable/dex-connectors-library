// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_pingpp::Client;
use serde_json::json;
use std::{error::Error, io::Write, sync::Arc, thread, time::Duration};
use tiny_http::{Response, Server, StatusCode};

pub struct RecordedProviderServer {
    pub expected: serde_json::Value,
    settings: tempfile::NamedTempFile,
    server: thread::JoinHandle<()>,
}
impl RecordedProviderServer {
    pub fn start(operation: &'static str) -> Result<Self, Box<dyn Error>> {
        let listener = Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
        let mut settings = tempfile::NamedTempFile::new()?;
        let config = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"pingpp","connectionName":"pingpp","provider":"pingpp",
            "modulePath":"github.com/superdurable/dex-connectors-library/connectors/pingpp/go",
            "configuration":{"baseUrl":format!("http://{}",listener.server_addr()),"timeout":0,"maxResponseBytes":0},
            "credentials":{"api_key": "sk_test_sampleSecret"}
        }]});
        settings.write_all(&serde_json::to_vec(&config)?)?;
        let recorded: serde_json::Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json"))?;
        let name = format!("{operation}-fetched");
        let scenario = recorded["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|s| s["name"] == name)
            .unwrap();
        let expected = scenario["expected"]["output"].clone();
        let body = scenario["exchanges"][0]["body"]
            .as_str()
            .unwrap()
            .to_owned();
        let server = thread::spawn(move || {
            for attempt in 1..=2 {
                let req = listener
                    .recv_timeout(Duration::from_secs(40))
                    .unwrap()
                    .expect("provider request");
                assert_eq!(req.method(), &tiny_http::Method::Get);
                assert_eq!(req.url(), "/v1/charges/ch_sample123");
                assert!(req.headers().iter().any(|h| h.field.equiv("Authorization")
                    && h.value.as_str() == "Basic c2tfdGVzdF9zYW1wbGVTZWNyZXQ6"));
                let status = if attempt == 1 { 503 } else { 200 };
                req.respond(
                    Response::from_string(body.clone()).with_status_code(StatusCode(status)),
                )
                .unwrap();
            }
        });
        Ok(Self {
            settings,
            server,
            expected,
        })
    }
    pub fn client(&self) -> Result<Arc<Client>, Box<dyn Error>> {
        let project =
            dex_connectors_sdk::projectconfig::load_dex_web_project(self.settings.path())?;
        Ok(Arc::new(Client::from_project(&project, "pingpp")?))
    }
    pub fn verify(self) {
        self.server.join().expect("Ping++ provider assertions");
    }
}
