// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_useasy::Client;
use dex_connectors_sdk::projectconfig::*;
use dex_connectors_sdk::providerhttp::*;
use serde_json::{Value, json};
use std::{
    error::Error,
    sync::{
        Arc,
        atomic::{AtomicUsize, Ordering},
    },
    time::Duration,
};

pub struct RecordedProvider {
    pub scenario: Value,
    pub calls: AtomicUsize,
}
impl RecordedProvider {
    pub fn new(name: &str) -> Self {
        let fixtures: Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json")).unwrap();
        let scenario = fixtures["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|s| s["name"] == name)
            .unwrap()
            .clone();
        Self {
            scenario,
            calls: AtomicUsize::new(0),
        }
    }
    pub fn client(self: &Arc<Self>) -> Result<(Arc<Client>, ConnectionStore), Box<dyn Error>> {
        let objects: Arc<dyn ObjectStore> = Arc::new(InMemoryObjectStore::new());
        let scope = Scope::new("useasy-status", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("useasy", "useasy"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(
                    json!({"app_id":"1011","secret_key":"private-test-key"}),
                )?,
                expires_at: None,
                auth_method: "api_key".into(),
            },
        )?;
        let settings = serde_json::from_value(
            json!({"baseUrl":"https://openapi.useasy.cn","timeout":0, "maxResponseBytes":0}),
        )?;
        let entry = ConnectionConfiguration::new(
            "useasy",
            "useasy",
            "github.com/superdurable/dex-connectors-library/connectors/useasy/go",
            "useasy",
            settings,
        );
        let configurations = ConfigurationStore::new(objects.clone(), scope.clone())?;
        let (written, _) = configurations
            .write_configuration(0, &Configuration::new(scope.clone(), 1, vec![entry]))?;
        let snapshot = configurations.freeze_configuration(written.revision)?;
        let project = load_project_from_object_store(objects, scope, snapshot, None, None)?;
        Ok((
            Arc::new(Client::from_project_with_transport(
                &project,
                "useasy",
                self.clone(),
            )?),
            connections,
        ))
    }
}
impl ProviderHttpTransport for RecordedProvider {
    fn send(
        &self,
        request: &ProviderHttpRequest,
        _: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        let index = self.calls.fetch_add(1, Ordering::SeqCst);
        let exchange = &self.scenario["exchanges"][0];
        assert_eq!(
            request.url,
            format!(
                "https://openapi.useasy.cn{}",
                exchange["path"].as_str().unwrap()
            )
        );
        let headers: std::collections::BTreeMap<_, _> = request
            .headers
            .iter()
            .map(|(key, value)| (key.as_str(), value.as_str()))
            .collect();
        let secret = if index < 2 {
            "private-test-key"
        } else {
            "rotated-key"
        };
        use base64::Engine;
        use hmac::{Hmac, Mac};
        let mut mac = Hmac::<sha2::Sha256>::new_from_slice(secret.as_bytes()).unwrap();
        mac.update(
            format!(
                "{}{}{}",
                headers["Appid"], headers["Timestamp"], headers["Nonce"]
            )
            .as_bytes(),
        );
        assert_eq!(
            headers["Signature"],
            base64::engine::general_purpose::STANDARD.encode(mac.finalize().into_bytes())
        );
        let status = if index == 0 { 503 } else { 200 };
        let response_body = exchange["body"].as_str().unwrap();
        Ok(ProviderHttpResponse::new(
            status,
            ResponseHeaders::new(vec![]),
            Box::new(std::io::Cursor::new(response_body.as_bytes().to_vec())),
        ))
    }
}
