// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_meta_facebook_lead_ads::Client;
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
            "getLead" => "getLead-mixed-provider-keys",
            "listLeadForms" => "listLeadForms-cursor-encoding",
            "listLeads" => "listLeads-metadataOnly",
            _ => panic!("unexpected operation {operation}"),
        };
        let scenario = recorded["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|s| s["name"] == name)
            .unwrap();
        let input = scenario["input"].clone();
        let exchange = &scenario["exchanges"][0];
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
                assert_eq!(req.url(), format!("/v25.0{path}"));
                assert!(
                    req.headers()
                        .iter()
                        .any(|h| h.field.equiv("Accept") && h.value.as_str() == "application/json")
                );
                assert!(req.headers().iter().any(|h| h.field.equiv("Authorization")
                    && h.value.as_str() == "Bearer test-page-token"));
                assert!(req.headers().iter().any(|h| h.field.equiv("User-Agent")
                    && h.value.as_str() == "Dex Connector (https://superdurable.io)"));
                assert!(
                    !req.headers()
                        .iter()
                        .any(|h| h.field.equiv("Idempotency-Key"))
                );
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
        let scope = Scope::new("facebook-lead-ads-metadata", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("facebook-lead-ads", "facebook-lead-ads"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(
                    json!({"page_access_token":"test-page-token"}),
                )?,
                expires_at: None,
                auth_method: "api_key".into(),
            },
        )?;
        let settings = serde_json::from_value(
            json!({"baseUrl":format!("{}/v25.0",self.origin), "timeout":0, "maxResponseBytes":0}),
        )?;
        let entry = ConnectionConfiguration::new(
            "facebook-lead-ads",
            "facebook-lead-ads",
            "github.com/superdurable/dex-connectors-library/connectors/meta/facebook-lead-ads/go",
            "facebook-lead-ads",
            settings,
        );
        let configurations = ConfigurationStore::new(objects.clone(), scope.clone())?;
        let (written, _) = configurations
            .write_configuration(0, &Configuration::new(scope.clone(), 1, vec![entry]))?;
        let snapshot = configurations.freeze_configuration(written.revision)?;
        let project = load_project_from_object_store(objects, scope, snapshot, None, None)?;
        Ok(Arc::new(Client::from_project(
            &project,
            "facebook-lead-ads",
        )?))
    }
    pub fn verify(self) {
        self.server
            .join()
            .expect("FacebookLeadAds provider assertions");
    }
}
