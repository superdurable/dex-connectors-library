// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_xiaoetech::Client;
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
        let scope = Scope::new("xiaoetech-status", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("xiaoetech", "xiaoetech"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(
                    json!({"client_id":"xop-test","secret_key":"REDACTED_SECRET_KEY","app_id":"app-test"}),
                )?,
                expires_at: None,
                auth_method: "api_key".into(),
            },
        )?;
        let settings = serde_json::from_value(
            json!({"baseUrl":"https://api.xiaoe-tech.com","timeout":0, "maxResponseBytes":0}),
        )?;
        let entry = ConnectionConfiguration::new(
            "xiaoetech",
            "xiaoetech",
            "github.com/superdurable/dex-connectors-library/connectors/xiaoetech/go",
            "xiaoetech",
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
                "xiaoetech",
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
        let is_token = matches!(index, 0 | 3);
        let exchange = &self.scenario["exchanges"][usize::from(!is_token)];
        let url = url::Url::parse(&request.url).unwrap();
        assert_eq!(url.path(), exchange["path"].as_str().unwrap());
        let parameters: std::collections::BTreeMap<_, _> = url.query_pairs().collect();
        if is_token {
            assert_eq!(
                parameters["secret_key"],
                if index == 0 {
                    "REDACTED_SECRET_KEY"
                } else {
                    "rotated-key"
                }
            );
        } else {
            assert_eq!(
                serde_json::from_slice::<serde_json::Value>(&request.body).unwrap()["access_token"],
                "REDACTED_ACCESS_TOKEN"
            );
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
