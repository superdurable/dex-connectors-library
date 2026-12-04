// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_feihan::Client;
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
            "connectorId":"feihan","connectionName":"feihan","provider":"feihan",
            "modulePath":"github.com/superdurable/dex-connectors-library/connectors/feihan/go",
            "configuration":{"baseUrl":format!("http://{}",listener.server_addr()),"timeout":0,"maxResponseBytes":0},
            "credentials":{"project_id":"A12345","password":"project-password","key_str":"private-key"}
        }]});
        settings.write_all(&serde_json::to_vec(&config)?)?;
        let recorded: serde_json::Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json"))?;
        let name = format!("{operation}-found");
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
        let path = scenario["exchanges"][0]["path"]
            .as_str()
            .unwrap()
            .to_owned();
        let exchange = &scenario["exchanges"][0];
        let expected_request = exchange["form"].clone();
        let server = thread::spawn(move || {
            for attempt in 1..=2 {
                let mut req = listener
                    .recv_timeout(Duration::from_secs(40))
                    .unwrap()
                    .expect("provider request");
                assert_eq!(req.method(), &tiny_http::Method::Post);
                assert_eq!(req.url(), path);
                assert!(req.headers().iter().any(|h| h.field.equiv("Content-Type")
                    && h.value.as_str() == "application/x-www-form-urlencoded"));
                let mut bytes = Vec::new();
                req.as_reader().read_to_end(&mut bytes).unwrap();
                let mut form = std::collections::BTreeMap::<String, Vec<String>>::new();
                for (name, value) in form_urlencoded::parse(&bytes) {
                    form.entry(name.into_owned())
                        .or_default()
                        .push(value.into_owned());
                }
                assert_eq!(expected_request, serde_json::json!(form));
                let status = if attempt == 1 { 503 } else { 200 };
                let response =
                    Response::from_string(body.clone()).with_status_code(StatusCode(status));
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
        Ok(Arc::new(Client::from_project(&project, "feihan")?))
    }
    pub fn verify(self) {
        self.server.join().expect("Feihan provider assertions");
    }
}
