// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_getui::Client;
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
            .find(|s| s["name"] == "getDailyPushReport-found")
            .unwrap()
            .clone();
        Self {
            scenario,
            calls: AtomicUsize::new(0),
        }
    }
    pub fn client(self: &Arc<Self>) -> Result<Arc<Client>, Box<dyn Error>> {
        let objects: Arc<dyn ObjectStore> = Arc::new(InMemoryObjectStore::new());
        let scope = Scope::new("getui-reports", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("getui", "getui"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(
                    json!({"appId":"test-app","appKey":"test-appkey","masterSecret":"test-mastersecret"}),
                )?,
                expires_at: None,
                auth_method: "api_key".into(),
            },
        )?;
        let settings = serde_json::from_value(json!({ "timeout":0, "maxResponseBytes":0}))?;
        let entry = ConnectionConfiguration::new(
            "getui",
            "getui",
            "github.com/superdurable/dex-connectors-library/connectors/getui/go",
            "getui",
            settings,
        );
        let configurations = ConfigurationStore::new(objects.clone(), scope.clone())?;
        let (written, _) = configurations
            .write_configuration(0, &Configuration::new(scope.clone(), 1, vec![entry]))?;
        let snapshot = configurations.freeze_configuration(written.revision)?;
        let project = load_project_from_object_store(objects, scope, snapshot, None, None)?;
        Ok(Arc::new(Client::from_project_with_transport(
            &project,
            "getui",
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
        use sha2::{Digest, Sha256};
        let index = self.calls.fetch_add(1, Ordering::SeqCst);
        let exchange = &self.scenario["exchanges"][usize::from(index > 0)];
        assert_eq!(
            request.url,
            format!(
                "https://restapi.getui.com{}",
                exchange["path"].as_str().unwrap()
            )
        );
        assert_eq!(request.method, exchange["method"]);
        if index == 0 {
            let auth: Value = serde_json::from_slice(&request.body).unwrap();
            assert_eq!(auth["appkey"], "test-appkey");
            let stamp = auth["timestamp"].as_str().unwrap();
            assert_eq!(
                auth["sign"],
                hex::encode(Sha256::digest(format!(
                    "test-appkey{stamp}test-mastersecret"
                )))
            );
        } else {
            assert!(
                request
                    .headers
                    .iter()
                    .any(|(k, v)| k == "Token" && v == "test-token")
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
