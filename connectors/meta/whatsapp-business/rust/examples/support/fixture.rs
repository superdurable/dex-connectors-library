// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_meta_whatsapp_business::Client;
use serde_json::json;
use std::{error::Error, io::Write, sync::Arc, thread, time::Duration};
use tiny_http::{Response, Server, StatusCode};

pub struct WhatsAppApi {
    pub scenario: serde_json::Value,
    settings: tempfile::NamedTempFile,
    server: thread::JoinHandle<()>,
}
impl WhatsAppApi {
    pub fn start(operation: &'static str) -> Result<Self, Box<dyn Error>> {
        let listener = Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
        let mut settings = tempfile::NamedTempFile::new()?;
        let config = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"whatsapp-business","connectionName":"whatsapp-business","provider":"whatsapp-business",
            "modulePath":"github.com/superdurable/dex-connectors-library/connectors/meta/whatsapp-business/go",
            "configuration":{"baseUrl":format!("http://{}",listener.server_addr()),"timeout":0,"maxResponseBytes":0},
            "credentials":{"access_token":"test-system-user-token"}
        }]});
        settings.write_all(&serde_json::to_vec(&config)?)?;
        let fixtures: serde_json::Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json"))?;
        let scenario = fixtures["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|row| row["name"] == operation)
            .unwrap()
            .clone();
        let mut exchanges = scenario["exchanges"].as_array().unwrap().clone();
        let mut unavailable = exchanges[0].clone();
        unavailable["status"] = json!(503);
        exchanges.insert(0, unavailable);
        let server = thread::spawn(move || {
            for exchange in exchanges {
                let mut request = listener
                    .recv_timeout(Duration::from_secs(40))
                    .unwrap()
                    .expect("WhatsApp Business API request");
                assert_eq!(request.method().as_str(), exchange["method"]);
                assert!(
                    request
                        .headers()
                        .iter()
                        .any(|h| h.field.equiv("Authorization")
                            && h.value.as_str() == "Bearer test-system-user-token")
                );
                if let Some(expected) = exchange.get("requestBody") {
                    let mut bytes = Vec::new();
                    request.as_reader().read_to_end(&mut bytes).unwrap();
                    assert_eq!(
                        serde_json::from_slice::<serde_json::Value>(&bytes).unwrap(),
                        *expected
                    );
                }
                if exchange["method"] == "GET" {
                    assert_eq!(
                        request.url(),
                        "/123456789/phone_numbers?after=cursor%2F%2Bvalue"
                    );
                } else {
                    assert_eq!(request.url(), exchange["path"].as_str().unwrap());
                }
                let status = u16::try_from(exchange["status"].as_u64().unwrap()).unwrap();
                request
                    .respond(
                        Response::from_string(exchange["body"].as_str().unwrap())
                            .with_status_code(StatusCode(status)),
                    )
                    .unwrap();
            }
        });
        Ok(Self {
            scenario,
            settings,
            server,
        })
    }
    pub fn client(&self) -> Result<Arc<Client>, Box<dyn Error>> {
        let project =
            dex_connectors_sdk::projectconfig::load_dex_web_project(self.settings.path())?;
        Ok(Arc::new(Client::from_project(
            &project,
            "whatsapp-business",
        )?))
    }
    pub fn verify(self) {
        self.server
            .join()
            .expect("WhatsApp Business provider assertions");
    }
}
