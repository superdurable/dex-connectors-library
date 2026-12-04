// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_heap::Client;
use serde_json::{Value, json};
use std::{error::Error, io::Write, sync::Arc, thread, time::Duration};
use tiny_http::{Response, Server, StatusCode};

pub struct HeapApi {
    settings: tempfile::NamedTempFile,
    server: thread::JoinHandle<()>,
}
impl HeapApi {
    pub fn start(operation: &'static str) -> Result<Self, Box<dyn Error>> {
        let listener = Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
        let mut settings = tempfile::NamedTempFile::new()?;
        let config = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"heap","connectionName":"heap","provider":"heap",
            "modulePath":"github.com/superdurable/dex-connectors-library/connectors/heap/go",
            "configuration":{"appId":"12345","baseUrl":format!("http://{}",listener.server_addr())},
            "credentials":{}
        }]});
        settings.write_all(&serde_json::to_vec(&config)?)?;
        let server = thread::spawn(move || {
            let mut previous: Option<Value> = None;
            let mut last_event_key = String::new();
            for attempt in 1..=if operation == "TrackEvent" { 4 } else { 2 } {
                let mut req = listener
                    .recv_timeout(Duration::from_secs(40))
                    .unwrap()
                    .expect("provider request");
                let expected_path = match operation {
                    "SetUserProperties" => "/api/add_user_properties",
                    "SetAccountProperties" => "/api/add_account_properties",
                    "TrackEvent" => "/api/track",
                    _ => panic!("unexpected operation"),
                };
                assert_eq!(req.url(), expected_path);
                let body: Value = serde_json::from_reader(req.as_reader()).unwrap();
                assert_eq!(body["app_id"], "12345");
                if attempt % 2 == 0 {
                    assert_eq!(previous.as_ref(), Some(&body));
                } else if operation == "TrackEvent" {
                    let key = body["idempotency_key"].as_str().unwrap();
                    assert!(
                        key.len() == 64
                            && key
                                .bytes()
                                .all(|b| b.is_ascii_hexdigit() && !b.is_ascii_uppercase())
                    );
                    assert_ne!(last_event_key, key);
                    last_event_key = key.to_owned();
                }
                previous = Some(body);
                let status = if attempt % 2 == 1 { 503 } else { 200 };
                req.respond(Response::from_string("").with_status_code(StatusCode(status)))
                    .unwrap();
            }
        });
        Ok(Self { settings, server })
    }
    pub fn client(&self) -> Result<Arc<Client>, Box<dyn Error>> {
        let project =
            dex_connectors_sdk::projectconfig::load_dex_web_project(self.settings.path())?;
        Ok(Arc::new(Client::from_project(&project, "heap")?))
    }
    pub fn verify(self) {
        self.server.join().expect("Heap provider assertions");
    }
}
