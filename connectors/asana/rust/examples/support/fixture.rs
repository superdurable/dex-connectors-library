// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_asana::Client;
use dex_connectors_sdk::projectconfig::{
    Configuration, ConfigurationStore, ConnectionConfiguration, ConnectionKey, ConnectionStore,
    CredentialMaterial, InMemoryObjectStore, ObjectStore, Scope, load_project_from_object_store,
};
use serde_json::json;
use std::{error::Error, sync::Arc, thread, time::Duration};
use tiny_http::{Response, Server, StatusCode};

pub struct RecordedProviderServer {
    pub input: serde_json::Value,
    pub expected: serde_json::Value,
    origin: String,
    server: thread::JoinHandle<()>,
}
impl RecordedProviderServer {
    pub fn start(operation: &'static str) -> Result<Self, Box<dyn Error>> {
        let listener = Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
        let origin = format!("http://{}", listener.server_addr());
        let recorded: serde_json::Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json"))?;
        let name = match operation {
            "updateTask" => "updateTask-fields-after-move-status-503-then-success",
            "createTask" => "createTask-recover-accepted-id",
            "addComment" => "addComment-recover-accepted-id",
            "getTask" => "getTask_found",
            "listTasks" => "listTasks_listed_page",
            _ => panic!("unexpected operation {operation}"),
        };
        let scenario = recorded["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|s| s["name"] == name)
            .unwrap();
        let input = scenario["input"].clone();
        let exchanges = scenario["exchanges"].as_array().unwrap().clone();
        let expected = scenario["expected"]["output"].clone();
        let has_recorded_retry = scenario.get("intermediate").is_some();
        let server = thread::spawn(move || {
            for pass in 0..(if has_recorded_retry { 1 } else { 2 }) {
                for (index, exchange) in exchanges.iter().enumerate() {
                    let mut request = listener
                        .recv_timeout(Duration::from_secs(40))
                        .unwrap()
                        .expect("provider request");
                    assert_eq!(
                        request.method().as_str(),
                        exchange["method"].as_str().unwrap()
                    );
                    assert_eq!(request.url(), expected_path(exchange));
                    for (key, values) in exchange["requestHeaders"].as_object().unwrap() {
                        assert!(
                            request.headers().iter().any(|h| h
                                .field
                                .as_str()
                                .as_str()
                                .eq_ignore_ascii_case(key)
                                && h.value.as_str() == values[0].as_str().unwrap())
                        );
                    }
                    assert!(
                        !request
                            .headers()
                            .iter()
                            .any(|h| h.field.equiv("Idempotency-Key"))
                    );
                    let mut bytes = Vec::new();
                    request.as_reader().read_to_end(&mut bytes).unwrap();
                    if let Some(body) = exchange.get("requestBody") {
                        assert_eq!(
                            &serde_json::from_slice::<serde_json::Value>(&bytes).unwrap(),
                            body
                        );
                    } else {
                        assert!(bytes.is_empty());
                    }
                    let status = if !has_recorded_retry && pass == 0 && index + 1 == exchanges.len()
                    {
                        503
                    } else {
                        exchange["status"].as_u64().unwrap() as u16
                    };
                    let mut response =
                        Response::from_string(exchange["body"].as_str().unwrap_or(""))
                            .with_status_code(StatusCode(status));
                    for (name, value) in exchange["headers"].as_object().unwrap() {
                        response.add_header(
                            tiny_http::Header::from_bytes(
                                name.as_bytes(),
                                value.as_str().unwrap().as_bytes(),
                            )
                            .unwrap(),
                        );
                    }
                    request.respond(response).unwrap();
                }
            }
        });
        Ok(Self {
            origin,
            server,
            expected,
            input,
        })
    }
    pub fn client(&self) -> Result<Arc<Client>, Box<dyn Error>> {
        let objects: Arc<dyn ObjectStore> = Arc::new(InMemoryObjectStore::new());
        let scope = Scope::new("asana-metadata", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("asana", "asana"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(json!({"access_token":"asana-access-token"}))?,
                expires_at: None,
                auth_method: "api_key".into(),
            },
        )?;
        let settings = serde_json::from_value(
            json!({"endpoint":format!("{}/api/1.0",self.origin), "pollInterval":0, "maxResponseBytes":0}),
        )?;
        let entry = ConnectionConfiguration::new(
            "asana",
            "asana",
            "github.com/superdurable/dex-connectors-library/connectors/asana/go",
            "asana",
            settings,
        );
        let configurations = ConfigurationStore::new(objects.clone(), scope.clone())?;
        let (written, _) = configurations
            .write_configuration(0, &Configuration::new(scope.clone(), 1, vec![entry]))?;
        let snapshot = configurations.freeze_configuration(written.revision)?;
        let project = load_project_from_object_store(objects, scope, snapshot, None, None)?;
        Ok(Arc::new(Client::from_project(&project, "asana")?))
    }
    pub fn verify(self) {
        self.server.join().expect("Asana provider assertions");
    }
}

fn expected_path(exchange: &serde_json::Value) -> String {
    let mut path = exchange["path"].as_str().unwrap().to_owned();
    if let Some(query) = exchange["query"].as_object() {
        let mut params = form_urlencoded::Serializer::new(String::new());
        for (key, values) in query {
            for value in values.as_array().unwrap() {
                params.append_pair(key, value.as_str().unwrap());
            }
        }
        let encoded = params.finish().replace('*', "%2A").replace("%7E", "~");
        if !encoded.is_empty() {
            path.push('?');
            path.push_str(&encoded);
        }
    }
    format!("/api/1.0{path}")
}
