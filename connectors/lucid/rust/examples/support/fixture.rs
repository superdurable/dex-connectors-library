// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_lucid::Client;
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
        let config = serde_json::json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"lucid","connectionName":"lucid","provider":"lucid",
            "modulePath":"github.com/superdurable/dex-connectors-library/connectors/lucid/go",
            "configuration":{"baseUrl":format!("http://{}/v1",listener.server_addr()),"timeout":0,"maxResponseBytes":0},
            "credentials":{"api_key":"sample-lucid-key"}
        }]});
        settings.write_all(&serde_json::to_vec(&config)?)?;
        let recorded: serde_json::Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json"))?;
        let name = format!(
            "{operation}-{}",
            if operation == "getDocument" {
                "found"
            } else {
                "listed"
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
        let path = format!("/v1{}", scenario["exchanges"][0]["path"].as_str().unwrap());
        let exchange = &scenario["exchanges"][0];
        let query = exchange
            .get("query")
            .cloned()
            .unwrap_or_else(|| serde_json::json!({}));
        let method = exchange["method"].as_str().unwrap().to_string();
        let payload = exchange.get("requestBody").cloned();
        let link = exchange["headers"]["Link"].as_str().map(str::to_owned);
        let server = thread::spawn(move || {
            for attempt in 1..=2 {
                let mut req = listener
                    .recv_timeout(Duration::from_secs(40))
                    .unwrap()
                    .expect("provider request");
                assert_eq!(req.method().as_str(), method);
                assert!(
                    req.headers()
                        .iter()
                        .any(|h| h.field.equiv("Lucid-Api-Version") && h.value.as_str() == "1")
                );
                if let Some(payload) = &payload {
                    assert_eq!(
                        serde_json::from_reader::<_, serde_json::Value>(req.as_reader()).unwrap(),
                        *payload
                    );
                }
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
                    && h.value.as_str() == "Bearer sample-lucid-key"));
                let status = if attempt == 1 { 503 } else { 200 };
                let mut response =
                    Response::from_string(body.clone()).with_status_code(StatusCode(status));
                if let Some(link) = &link {
                    response
                        .add_header(tiny_http::Header::from_bytes("Link", link.as_str()).unwrap());
                }
                req.respond(response).unwrap();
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
        Ok(Arc::new(Client::from_project(&project, "lucid")?))
    }
    pub fn verify(self) {
        self.server.join().expect("Lucid provider assertions");
    }
}
