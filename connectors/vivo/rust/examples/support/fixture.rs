// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_vivo::Client;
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
            .find(|s| s["name"] == "getOnlineVersion-success")
            .unwrap()
            .clone();
        Self {
            scenario,
            calls: AtomicUsize::new(0),
        }
    }
    pub fn client(self: &Arc<Self>) -> Result<Arc<Client>, Box<dyn Error>> {
        let objects: Arc<dyn ObjectStore> = Arc::new(InMemoryObjectStore::new());
        let scope = Scope::new("vivo-vivo", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("vivo", "vivo"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(
                    json!({"account":"test-account","secret":"test-secret"}),
                )?,
                expires_at: None,
                auth_method: "api_key".into(),
            },
        )?;
        let settings = serde_json::from_value(json!({"timeout":0, "maxResponseBytes":0}))?;
        let entry = ConnectionConfiguration::new(
            "vivo",
            "vivo",
            "github.com/superdurable/dex-connectors-library/connectors/vivo/go",
            "vivo",
            settings,
        );
        let configurations = ConfigurationStore::new(objects.clone(), scope.clone())?;
        let (written, _) = configurations
            .write_configuration(0, &Configuration::new(scope.clone(), 1, vec![entry]))?;
        let snapshot = configurations.freeze_configuration(written.revision)?;
        let project = load_project_from_object_store(objects, scope, snapshot, None, None)?;
        Ok(Arc::new(Client::from_project_with_transport(
            &project,
            "vivo",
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
        let exchange = &self.scenario["exchanges"][0];
        assert_eq!(request.method, exchange["method"].as_str().unwrap());
        use hmac::{Hmac, Mac};
        assert_eq!(
            request.url,
            format!(
                "https://developer-api.vivo.com.cn{}",
                exchange["path"].as_str().unwrap()
            )
        );
        let body: Value = serde_json::from_slice(&request.body).unwrap();
        assert_eq!(body["account"], "test-account");
        assert_eq!(body["bizParam"], exchange["requestBody"]["bizParam"]);
        assert!(body["timestamp"].as_i64().unwrap() > 0);
        let message = format!(
            "account=test-account&bizParam={}&timestamp={}",
            body["bizParam"], body["timestamp"]
        );
        let mut hmac = Hmac::<sha2::Sha256>::new_from_slice(b"test-secret").unwrap();
        hmac.update(message.as_bytes());
        assert_eq!(
            hex::encode(hmac.finalize().into_bytes()),
            body["sign"].as_str().unwrap()
        );
        let status = if index == 0 { 503 } else { 200 };
        Ok(ProviderHttpResponse::new(
            status,
            ResponseHeaders::new(vec![]),
            Box::new(std::io::Cursor::new(
                exchange["body"].as_str().unwrap().as_bytes().to_vec(),
            )),
        ))
    }
}
