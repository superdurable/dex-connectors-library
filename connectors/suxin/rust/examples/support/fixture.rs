// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_suxin::Client;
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
    pub fn new() -> Self {
        let fixtures: Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json")).unwrap();
        let scenario = fixtures["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|s| s["name"] == "listOrganizations-success")
            .unwrap()
            .clone();
        Self {
            scenario,
            calls: AtomicUsize::new(0),
        }
    }
    pub fn client(self: &Arc<Self>) -> Result<Arc<Client>, Box<dyn Error>> {
        let objects: Arc<dyn ObjectStore> = Arc::new(InMemoryObjectStore::new());
        let scope = Scope::new("suxin-suxin", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("suxin", "suxin"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(
                    json!({"app_id":"app_test_123","api_key":"sk_test_123"}),
                )?,
                expires_at: None,
                auth_method: "api_key".into(),
            },
        )?;
        let settings = serde_json::from_value(
            json!({"baseUrl":"https://pc.suxin365.com/","timeout":0, "maxResponseBytes":0}),
        )?;
        let entry = ConnectionConfiguration::new(
            "suxin",
            "suxin",
            "github.com/superdurable/dex-connectors-library/connectors/suxin/go",
            "suxin",
            settings,
        );
        let configurations = ConfigurationStore::new(objects.clone(), scope.clone())?;
        let (written, _) = configurations
            .write_configuration(0, &Configuration::new(scope.clone(), 1, vec![entry]))?;
        let snapshot = configurations.freeze_configuration(written.revision)?;
        let project = load_project_from_object_store(objects, scope, snapshot, None, None)?;
        Ok(Arc::new(Client::from_project_with_transport(
            &project,
            "suxin",
            self.clone(),
        )?))
    }
}
impl ProviderHttpTransport for RecordedProvider {
    fn send(
        &self,
        request: &ProviderHttpRequest,
        _: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        let index = self.calls.fetch_add(1, Ordering::SeqCst);
        let is_token = index.is_multiple_of(2);
        let exchange = &self.scenario["exchanges"][if is_token { 0 } else { 1 }];
        assert_eq!(request.method, exchange["method"].as_str().unwrap());
        if is_token {
            assert_eq!(request.url, "https://pc.suxin365.com/api/v1/auth/token");
            assert_eq!(
                serde_json::from_slice::<Value>(&request.body).unwrap(),
                exchange["requestBody"]
            );
        } else {
            assert_eq!(
                request.url,
                "https://pc.suxin365.com/api/v1/org/list?userId=123456"
            );
            assert!(
                request
                    .headers
                    .iter()
                    .any(|(k, v)| k.eq_ignore_ascii_case("Authorization")
                        && v == "Bearer synthetic-token")
            );
        }
        let status = if index == 1 { 503 } else { 200 };
        Ok(ProviderHttpResponse::new(
            status,
            ResponseHeaders::new(vec![]),
            Box::new(std::io::Cursor::new(
                exchange["body"].as_str().unwrap().as_bytes().to_vec(),
            )),
        ))
    }
}
