// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_lingxing::Client;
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
        let scope = Scope::new("lingxing-status", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("lingxing", "lingxing"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(
                    json!({"app_id":"REDACTED-APP-ID1","app_secret":"REDACTED_APP_SECRET"}),
                )?,
                expires_at: None,
                auth_method: "api_key".into(),
            },
        )?;
        let settings = serde_json::from_value(
            json!({"baseUrl":"https://openapi.lingxing.com","timeout":0, "maxResponseBytes":0}),
        )?;
        let entry = ConnectionConfiguration::new(
            "lingxing",
            "lingxing",
            "github.com/superdurable/dex-connectors-library/connectors/lingxing/go",
            "lingxing",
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
                "lingxing",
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
        let token_request = request.method == "POST";
        let exchange = &self.scenario["exchanges"][if token_request { 0 } else { 1 }];
        if token_request {
            assert!(request.url.ends_with("/api/auth-server/oauth/access-token"));
            assert!(index == 0 || index == 3);
            let expected = if index == 0 {
                "REDACTED_APP_SECRET"
            } else {
                "rotated-key"
            };
            assert!(
                std::str::from_utf8(&request.body)
                    .unwrap()
                    .contains(expected)
            );
        } else {
            assert!(request.url.contains("/erp/sc/data/seller/lists?"));
            assert!(
                request
                    .headers
                    .iter()
                    .any(|(key, value)| key.eq_ignore_ascii_case("Authorization")
                        && value == "Bearer REDACTED_ACCESS_TOKEN")
            );
            assert!(request.url.contains("sign="));
        }
        let status = if index == 1 { 503 } else { 200 };
        let response_body = exchange["body"].as_str().unwrap();
        Ok(ProviderHttpResponse::new(
            status,
            ResponseHeaders::new(vec![]),
            Box::new(std::io::Cursor::new(response_body.as_bytes().to_vec())),
        ))
    }
}
