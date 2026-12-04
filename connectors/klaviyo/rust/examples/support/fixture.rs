// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_klaviyo::Client;
use serde_json::{Value, json};
use std::{error::Error, io::Write, sync::Arc, thread, time::Duration};
use tiny_http::{Response, Server, StatusCode};

pub struct ProfilesApi {
    settings: tempfile::NamedTempFile,
    server: thread::JoinHandle<()>,
}
impl ProfilesApi {
    pub fn start(operation: &'static str) -> Result<Self, Box<dyn Error>> {
        let listener = Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
        let mut settings = tempfile::NamedTempFile::new()?;
        let config = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"klaviyo","connectionName":"klaviyo","provider":"klaviyo",
            "modulePath":"github.com/superdurable/dex-connectors-library/connectors/klaviyo/go",
            "configuration":{"baseUrl":format!("http://{}/api",listener.server_addr())},
            "credentials":{"private_api_key":"pk_native_fixture"}
        }]});
        settings.write_all(&serde_json::to_vec(&config)?)?;
        let server = thread::spawn(move || {
            let mut first_key = None;
            for attempt in 1..=2 {
                let mut req = listener
                    .recv_timeout(Duration::from_secs(40))
                    .unwrap()
                    .expect("provider request");
                assert!(req.headers().iter().any(|h| h.field.equiv("Authorization")
                    && h.value.as_str() == "Klaviyo-API-Key pk_native_fixture"));
                let (status, body) = match operation {
                    "CreateEvent" => {
                        assert_eq!(req.url(), "/api/events");
                        let payload: Value = serde_json::from_reader(req.as_reader()).unwrap();
                        let key = payload["data"]["attributes"]["unique_id"]
                            .as_str()
                            .unwrap()
                            .to_owned();
                        assert_eq!(key.len(), 64);
                        if attempt == 1 {
                            first_key = Some(key);
                            (201, json!({}))
                        } else {
                            assert_eq!(Some(key), first_key);
                            (202, json!({}))
                        }
                    }
                    "GetProfile" => {
                        assert_eq!(req.url(), "/api/profiles/sample");
                        (
                            if attempt == 1 { 503 } else { 200 },
                            json!({"data":{"type":"profile","id":"sample"}}),
                        )
                    }
                    "ListProfiles" => {
                        assert_eq!(
                            req.url(),
                            "/api/profiles?fields%5Bprofile%5D=email&page%5Bsize%5D=2"
                        );
                        (
                            if attempt == 1 { 503 } else { 200 },
                            json!({"data":[{"type":"profile","id":"sample"}],
                            "links":{"next":"https://other.invalid/profiles?page%5Bcursor%5D=second%2B%2F%3D"}}),
                        )
                    }
                    _ => unreachable!(),
                };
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
        Ok(Arc::new(Client::from_project(&project, "klaviyo")?))
    }
    pub fn verify(self) {
        self.server.join().expect("Klaviyo provider assertions");
    }
}
