// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_honor::Client;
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
            .find(|s| s["name"] == "lookupAppID-found")
            .unwrap()
            .clone();
        Self {
            scenario,
            calls: AtomicUsize::new(0),
        }
    }
    pub fn client(self: &Arc<Self>) -> Result<Arc<Client>, Box<dyn Error>> {
        let objects: Arc<dyn ObjectStore> = Arc::new(InMemoryObjectStore::new());
        let scope = Scope::new("honor-honor", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("honor", "honor"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(
                    json!({"clientID":"test-client","clientSecret":"test-secret"}),
                )?,
                expires_at: None,
                auth_method: "api_key".into(),
            },
        )?;
        let settings = serde_json::from_value(json!({"timeout":0, "maxResponseBytes":0}))?;
        let entry = ConnectionConfiguration::new(
            "honor",
            "honor",
            "github.com/superdurable/dex-connectors-library/connectors/honor/go",
            "honor",
            settings,
        );
        let configurations = ConfigurationStore::new(objects.clone(), scope.clone())?;
        let (written, _) = configurations
            .write_configuration(0, &Configuration::new(scope.clone(), 1, vec![entry]))?;
        let snapshot = configurations.freeze_configuration(written.revision)?;
        let project = load_project_from_object_store(objects, scope, snapshot, None, None)?;
        Ok(Arc::new(Client::from_project_with_transport(
            &project,
            "honor",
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
            assert_eq!(request.url, "https://iam.developer.honor.com/auth/token");
            assert_eq!(
                &request.body,
                b"client_id=test-client&client_secret=test-secret&grant_type=client_credentials"
            );
        } else {
            assert_eq!(
                request.url,
                "https://appmarket-openapi-drcn.cloud.honor.com/openapi/v1/publish/get-app-id?pkgName=com.example.app"
            );
            assert!(
                request
                    .headers
                    .iter()
                    .any(|(key, value)| key.eq_ignore_ascii_case("Authorization")
                        && value == "Bearer test-token")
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
