// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_shoplazza::Client;
use dex_connectors_sdk::projectconfig::{
    Configuration, ConfigurationStore, ConnectionConfiguration, ConnectionKey, ConnectionStore,
    CredentialMaterial, InMemoryObjectStore, ObjectStore, Scope, load_project_from_object_store,
};
use dex_connectors_sdk::providerhttp::{AddressPolicy, ProviderHttpClient};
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
        let name = format!("{operation}-int64");
        let scenario = recorded["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|s| s["name"] == name)
            .unwrap();
        let input = scenario["input"].clone();
        let exchange = &scenario["exchanges"][0];
        let path = exchange["path"].as_str().unwrap().to_owned();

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
                    format!("{path}?fields=id&fields=name&fields=domain&fields=currency")
                );
                assert!(
                    req.headers()
                        .iter()
                        .any(|h| h.field.equiv("Accept") && h.value.as_str() == "application/json")
                );
                assert!(
                    req.headers().iter().any(|h| h.field.equiv("Access-Token")
                        && h.value.as_str() == "test-shoplazza-token")
                );
                assert_eq!(req.body_length().unwrap_or(0), 0);
                let status = if attempt == 1 { 503 } else { 200 };
                req.respond(
                    Response::from_string(body.clone()).with_status_code(StatusCode(status)),
                )
                .unwrap();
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
        let scope = Scope::new("shoplazza-metadata", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("shoplazza", "shoplazza"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(
                    json!({"access_token":"test-shoplazza-token"}),
                )?,
                expires_at: None,
                auth_method: "api_key".into(),
            },
        )?;
        let settings = serde_json::from_value(
            json!({"shopDomain":"sample.myshoplaza.com", "timeout":0, "maxResponseBytes":0}),
        )?;
        let entry = ConnectionConfiguration::new(
            "shoplazza",
            "shoplazza",
            "github.com/superdurable/dex-connectors-library/connectors/shoplazza/go",
            "shoplazza",
            settings,
        );
        let configurations = ConfigurationStore::new(objects.clone(), scope.clone())?;
        let (written, _) = configurations
            .write_configuration(0, &Configuration::new(scope.clone(), 1, vec![entry]))?;
        let snapshot = configurations.freeze_configuration(written.revision)?;
        let project = load_project_from_object_store(objects, scope, snapshot, None, None)?;
        Ok(Arc::new(Client::from_project_with_transport(
            &project,
            "shoplazza",
            Arc::new(LoopbackProvider {
                origin: self.origin.clone(),
                http: ProviderHttpClient::new(
                    Duration::from_secs(10),
                    AddressPolicy::PrivateNetworkHttp,
                )?,
            }),
        )?))
    }
    pub fn verify(self) {
        self.server.join().expect("Shoplazza provider assertions");
    }
}

struct LoopbackProvider {
    origin: String,
    http: ProviderHttpClient,
}
impl dex_connectors_sdk::providerhttp::ProviderHttpTransport for LoopbackProvider {
    fn send(
        &self,
        request: &dex_connectors_sdk::providerhttp::ProviderHttpRequest,
        timeout: Duration,
    ) -> Result<
        dex_connectors_sdk::providerhttp::ProviderHttpResponse,
        dex_connectors_sdk::providerhttp::ProviderHttpError,
    > {
        let path = request
            .url
            .strip_prefix("https://sample.myshoplaza.com/")
            .expect("official origin");
        let mut local = request.clone();
        local.url = format!("{}/{path}", self.origin);
        self.http.send_traced_within(&local, timeout)
    }
}
