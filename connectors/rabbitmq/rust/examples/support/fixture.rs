// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_rabbitmq::Client;
use serde_json::json;
use std::{error::Error, io::Write, sync::Arc, thread, time::Duration};
use tiny_http::{Response, Server, StatusCode};

pub struct RabbitMQApi {
    pub scenario: serde_json::Value,
    settings: tempfile::NamedTempFile,
    server: thread::JoinHandle<()>,
}
impl RabbitMQApi {
    pub fn start(operation: &'static str) -> Result<Self, Box<dyn Error>> {
        let listener = Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
        let mut settings = tempfile::NamedTempFile::new()?;
        let config = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"rabbitmq","connectionName":"rabbitmq","provider":"rabbitmq",
            "modulePath":"github.com/superdurable/dex-connectors-library/connectors/rabbitmq/go",
            "configuration":{"managementUrl":format!("http://{}",listener.server_addr()),"timeout":0,"maxResponseBytes":0},
            "credentials":{"username":"observer","password":"sample-password"}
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
                    .expect("RabbitMQ API request");
                assert_eq!(request.method().as_str(), exchange["method"]);
                assert!(
                    request
                        .headers()
                        .iter()
                        .any(|h| h.field.equiv("Authorization")
                            && h.value.as_str() == "Basic b2JzZXJ2ZXI6c2FtcGxlLXBhc3N3b3Jk")
                );
                if let Some(expected) = exchange.get("requestBody") {
                    let mut bytes = Vec::new();
                    request.as_reader().read_to_end(&mut bytes).unwrap();
                    assert_eq!(
                        serde_json::from_slice::<serde_json::Value>(&bytes).unwrap(),
                        *expected
                    );
                }
                let expected_path = if request.method().as_str() == "GET" {
                    "/api/queues/%2F/work"
                } else {
                    "/api/exchanges/%2F/amq.direct/publish"
                };
                assert_eq!(request.url(), expected_path);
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
        Ok(Arc::new(Client::from_project(&project, "rabbitmq")?))
    }
    pub fn verify(self) {
        self.server.join().expect("RabbitMQ provider assertions");
    }
}
