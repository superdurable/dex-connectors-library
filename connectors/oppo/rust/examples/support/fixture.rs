// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_oppo::Client;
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
            .find(|s| s["name"] == "getPushQuota-found")
            .unwrap()
            .clone();
        Self {
            scenario,
            calls: AtomicUsize::new(0),
        }
    }
    pub fn client(self: &Arc<Self>) -> Result<Arc<Client>, Box<dyn Error>> {
        let objects: Arc<dyn ObjectStore> = Arc::new(InMemoryObjectStore::new());
        let scope = Scope::new("oppo-oppo", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("oppo", "oppo"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(
                    json!({"appKey":"test-app-key","masterSecret":"test-master-secret"}),
                )?,
                expires_at: None,
                auth_method: "api_key".into(),
            },
        )?;
        let settings = serde_json::from_value(json!({"timeout":0, "maxResponseBytes":0}))?;
        let entry = ConnectionConfiguration::new(
            "oppo",
            "oppo",
            "github.com/superdurable/dex-connectors-library/connectors/oppo/go",
            "oppo",
            settings,
        );
        let configurations = ConfigurationStore::new(objects.clone(), scope.clone())?;
        let (written, _) = configurations
            .write_configuration(0, &Configuration::new(scope.clone(), 1, vec![entry]))?;
        let snapshot = configurations.freeze_configuration(written.revision)?;
        let project = load_project_from_object_store(objects, scope, snapshot, None, None)?;
        Ok(Arc::new(Client::from_project_with_transport(
            &project,
            "oppo",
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
        let exchange = &self.scenario["exchanges"][index % 2];
        assert_eq!(request.method, exchange["method"].as_str().unwrap());
        if index.is_multiple_of(2) {
            use sha2::{Digest, Sha256};
            assert_eq!(
                request.url,
                format!(
                    "https://api.push.oppomobile.com{}",
                    exchange["path"].as_str().unwrap()
                )
            );
            let form: std::collections::HashMap<_, _> =
                form_urlencoded::parse(&request.body).collect();
            let timestamp = &form["timestamp"];
            assert!(timestamp.parse::<i64>().unwrap() > 0);
            assert_eq!(form["app_key"], "test-app-key");
            assert_eq!(
                form["sign"],
                hex::encode(Sha256::digest(format!(
                    "test-app-key{timestamp}test-master-secret"
                )))
            );
        } else {
            assert_eq!(
                request.url,
                format!(
                    "https://feedback.push.oppomobile.com{}",
                    exchange["path"].as_str().unwrap()
                )
            );
            assert!(
                request
                    .headers
                    .iter()
                    .any(|(k, v)| k.eq_ignore_ascii_case("Auth_token") && v == "secret-token")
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
