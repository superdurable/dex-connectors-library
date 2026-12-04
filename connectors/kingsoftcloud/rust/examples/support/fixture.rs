// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_kingsoftcloud::Client;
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
        let scope = Scope::new("kingsoftcloud-status", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("kingsoftcloud", "kingsoftcloud"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(
                    json!({"access_key_id":"test-access-key-id","secret_access_key":"test-secret-access-key"}),
                )?,
                expires_at: None,
                auth_method: "api_key".into(),
            },
        )?;
        let settings = serde_json::from_value(
            json!({"baseUrl":"https://iam.api.ksyun.com","timeout":0, "maxResponseBytes":0}),
        )?;
        let entry = ConnectionConfiguration::new(
            "kingsoftcloud",
            "kingsoftcloud",
            "github.com/superdurable/dex-connectors-library/connectors/kingsoftcloud/go",
            "kingsoftcloud",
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
                "kingsoftcloud",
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
        let (origin, query) = request.url.split_once('?').unwrap();
        assert_eq!(origin, "https://iam.api.ksyun.com/");
        let signed = query
            .split('&')
            .find_map(|pair| pair.strip_prefix("Signature="))
            .unwrap();
        let unsigned = query
            .split('&')
            .filter(|p| !p.starts_with("Signature="))
            .collect::<Vec<_>>()
            .join("&");
        use hmac::{Hmac, Mac};
        let key = if index < 2 {
            "test-secret-access-key"
        } else {
            "rotated-key"
        };
        let mut mac = Hmac::<sha2::Sha256>::new_from_slice(key.as_bytes()).unwrap();
        mac.update(unsigned.as_bytes());
        assert!(signed == hex::encode(mac.finalize().into_bytes()));
        let status = if index == 0 { 503 } else { 200 };
        let response_body = exchange["body"].as_str().unwrap();
        Ok(ProviderHttpResponse::new(
            status,
            ResponseHeaders::new(vec![]),
            Box::new(std::io::Cursor::new(response_body.as_bytes().to_vec())),
        ))
    }
}
