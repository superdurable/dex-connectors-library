// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_dada::Client;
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
            "connectorId":"dada","connectionName":"dada","provider":"dada",
            "modulePath":"github.com/superdurable/dex-connectors-library/connectors/dada/go",
            "configuration":{"baseUrl":format!("http://{}",listener.server_addr()),"timeout":0,"maxResponseBytes":0},
            "credentials":{"sourceID":"73753","appKey":"123456","appSecret":"abcdefg123"}
        }]});
        settings.write_all(&serde_json::to_vec(&config)?)?;
        let recorded: serde_json::Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json"))?;
        let name = format!("{operation}-success");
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
        let path = format!("{}", scenario["exchanges"][0]["path"].as_str().unwrap());
        let exchange = &scenario["exchanges"][0];
        let expected_request = exchange["requestBody"].clone();
        let server = thread::spawn(move || {
            for attempt in 1..=2 {
                let mut req = listener
                    .recv_timeout(Duration::from_secs(40))
                    .unwrap()
                    .expect("provider request");
                assert_eq!(req.method(), &tiny_http::Method::Post);
                assert_eq!(req.url(), path);
                assert!(req.headers().iter().any(|h| h.field.equiv("Content-Type")
                    && h.value.as_str() == "application/json; charset=utf-8"));
                let mut bytes = Vec::new();
                req.as_reader().read_to_end(&mut bytes).unwrap();
                let mut actual: serde_json::Value = serde_json::from_slice(&bytes).unwrap();
                let fields: std::collections::BTreeMap<_, _> = actual
                    .as_object()
                    .unwrap()
                    .iter()
                    .filter(|(name, _)| name.as_str() != "signature")
                    .collect();
                let mut message = String::from("abcdefg123");
                for (name, value) in fields {
                    message.push_str(name);
                    message.push_str(value.as_str().unwrap());
                }
                message.push_str("abcdefg123");
                use md5::{Digest, Md5};
                assert_eq!(
                    actual["signature"],
                    hex::encode_upper(Md5::digest(message.as_bytes()))
                );
                let seconds = actual["timestamp"]
                    .as_str()
                    .unwrap()
                    .parse::<u64>()
                    .unwrap();
                assert!(
                    std::time::SystemTime::now()
                        .duration_since(std::time::UNIX_EPOCH)
                        .unwrap()
                        .as_secs()
                        .abs_diff(seconds)
                        < 60
                );
                for field in ["signature", "timestamp"] {
                    actual[field] = expected_request[field].clone();
                }
                assert_eq!(expected_request, actual);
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
        Ok(Arc::new(Client::from_project(&project, "dada")?))
    }
    pub fn verify(self) {
        self.server.join().expect("Dada provider assertions");
    }
}
