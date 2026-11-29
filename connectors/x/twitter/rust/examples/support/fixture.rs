// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_x_twitter::Client;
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
        let origin = format!("http://{}/2", listener.server_addr());
        let mut settings = tempfile::NamedTempFile::new()?;
        let project = serde_json::json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"x-twitter","connectionName":"x-twitter","provider":"x-twitter",
            "modulePath":"github.com/superdurable/dex-connectors-library/connectors/x/twitter/go",
            "configuration":{"baseUrl":origin,"timeout":0,"maxResponseBytes":0},"credentials":{"access_token":"sample-x-access-token"}
        }]});
        settings.write_all(&serde_json::to_vec(&project)?)?;
        let recorded: serde_json::Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json"))?;
        let name = format!(
            "{operation}-{}",
            if operation == "getPost" {
                "found"
            } else {
                "success"
            }
        );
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
        let path = format!("/2{}", scenario["exchanges"][0]["path"].as_str().unwrap());
        let query = scenario["exchanges"][0]
            .get("query")
            .cloned()
            .unwrap_or(serde_json::json!({}));
        let server = thread::spawn(move || {
            for attempt in 1..=2 {
                let req = listener
                    .recv_timeout(Duration::from_secs(40))
                    .unwrap()
                    .expect("provider request");
                assert_eq!(req.method(), &tiny_http::Method::Get);
                let (resource, parameters) = req.url().split_once('?').unwrap_or((req.url(), ""));
                assert_eq!(resource, path);
                let mut actual = std::collections::BTreeMap::<String, Vec<String>>::new();
                for (key, value) in form_urlencoded::parse(parameters.as_bytes()) {
                    actual
                        .entry(key.into_owned())
                        .or_default()
                        .push(value.into_owned());
                }
                assert_eq!(serde_json::json!(actual), query);
                assert!(req.headers().iter().any(|h| h.field.equiv("Authorization")
                    && h.value.as_str() == "Bearer sample-x-access-token"));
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
        Ok(Arc::new(Client::from_project(&project, "x-twitter")?))
    }
    pub fn verify(self) {
        self.server.join().expect("X provider assertions");
    }
}
