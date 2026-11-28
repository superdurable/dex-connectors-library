// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_clickhouse::Client;
use serde_json::json;
use std::{error::Error, io::Write, sync::Arc, thread, time::Duration};
use tiny_http::{Response, Server, StatusCode};

pub struct DatabaseServer {
    pub expected: serde_json::Value,
    settings: tempfile::NamedTempFile,
    server: thread::JoinHandle<()>,
}
impl DatabaseServer {
    pub fn start(operation: &'static str) -> Result<Self, Box<dyn Error>> {
        let listener = Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
        let mut settings = tempfile::NamedTempFile::new()?;
        let config = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"clickhouse","connectionName":"clickhouse","provider":"clickhouse",
            "modulePath":"github.com/superdurable/dex-connectors-library/connectors/clickhouse/go",
            "configuration":{"baseUrl":format!("http://{}",listener.server_addr()),"timeout":0,"maxResponseBytes":0},
            "credentials":{"username":"reader","password":"sample-clickhouse-password"}
        }]});
        settings.write_all(&serde_json::to_vec(&config)?)?;
        let recorded: serde_json::Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json"))?;
        let name = format!("{operation}-listed");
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
                for (header, expected) in [
                    ("X-Clickhouse-User", "reader"),
                    ("X-Clickhouse-Key", "sample-clickhouse-password"),
                ] {
                    assert!(
                        req.headers()
                            .iter()
                            .any(|h| h.field.equiv(header) && h.value.as_str() == expected)
                    );
                }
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
        Ok(Arc::new(Client::from_project(&project, "clickhouse")?))
    }
    pub fn verify(self) {
        self.server.join().expect("ClickHouse provider assertions");
    }
}
