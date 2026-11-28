// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_baidu_maps::Client;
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
            "connectorId":"baidu-maps","connectionName":"baidu-maps","provider":"baidu-maps",
            "modulePath":"github.com/superdurable/dex-connectors-library/connectors/baidu/maps/go",
            "configuration":{"baseUrl":format!("http://{}",listener.server_addr()),"timeout":0,"maxResponseBytes":0},
            "credentials":{"access_key": "test-baidu-server-ak-123"}
        }]});
        settings.write_all(&serde_json::to_vec(&config)?)?;
        let recorded: serde_json::Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json"))?;
        let name = format!("{operation}-geocoded");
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
                assert_eq!(
                    req.url(),
                    "/geocoding/v3/?address=%E5%8C%97%E4%BA%AC%E5%B8%82%E6%B5%B7%E6%B7%80%E5%8C%BA%E4%B8%8A%E5%9C%B0%E5%8D%81%E8%A1%9710%E5%8F%B7&ak=test-baidu-server-ak-123&city=%E5%8C%97%E4%BA%AC%E5%B8%82&output=json"
                );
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
        Ok(Arc::new(Client::from_project(&project, "baidu-maps")?))
    }
    pub fn verify(self) {
        self.server.join().expect("Baidu Maps provider assertions");
    }
}
