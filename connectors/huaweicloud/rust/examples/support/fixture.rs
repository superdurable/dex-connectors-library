// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_huaweicloud::Client;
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
            .find(|s| s["name"] == "listAccessibleProjects-found")
            .unwrap()
            .clone();
        Self {
            scenario,
            calls: AtomicUsize::new(0),
        }
    }
    pub fn client(self: &Arc<Self>) -> Result<Arc<Client>, Box<dyn Error>> {
        let objects: Arc<dyn ObjectStore> = Arc::new(InMemoryObjectStore::new());
        let scope = Scope::new("huaweicloud-huaweicloud", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("huaweicloud", "huaweicloud"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(
                    json!({"account_name":"example-account","iam_username":"example-user","iam_password":"synthetic-test-password"}),
                )?,
                expires_at: None,
                auth_method: "api_key".into(),
            },
        )?;
        let settings = serde_json::from_value(json!({"timeout":0, "maxResponseBytes":0}))?;
        let entry = ConnectionConfiguration::new(
            "huaweicloud",
            "huaweicloud",
            "github.com/superdurable/dex-connectors-library/connectors/huaweicloud/go",
            "huaweicloud",
            settings,
        );
        let configurations = ConfigurationStore::new(objects.clone(), scope.clone())?;
        let (written, _) = configurations
            .write_configuration(0, &Configuration::new(scope.clone(), 1, vec![entry]))?;
        let snapshot = configurations.freeze_configuration(written.revision)?;
        let project = load_project_from_object_store(objects, scope, snapshot, None, None)?;
        Ok(Arc::new(Client::from_project_with_transport(
            &project,
            "huaweicloud",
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
            assert_eq!(request.url, "https://iam.myhuaweicloud.com/v3/auth/tokens");
            assert_eq!(
                serde_json::from_slice::<Value>(&request.body).unwrap(),
                exchange["requestBody"]
            );
        } else {
            assert_eq!(
                request.url,
                "https://iam.myhuaweicloud.com/v3/auth/projects"
            );
            assert!(
                request
                    .headers
                    .iter()
                    .any(|(k, v)| k.eq_ignore_ascii_case("X-Auth-Token")
                        && v == &format!("test-token-{}", index / 2))
            );
        }
        let status = if index == 1 {
            503
        } else {
            exchange["status"].as_u64().unwrap() as u16
        };
        Ok(ProviderHttpResponse::new(
            status,
            ResponseHeaders::new(if is_token {
                vec![(
                    "X-Subject-Token".into(),
                    format!("test-token-{}", index / 2),
                )]
            } else {
                vec![]
            }),
            Box::new(std::io::Cursor::new(
                exchange["body"].as_str().unwrap().as_bytes().to_vec(),
            )),
        ))
    }
}
