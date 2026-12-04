// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_tiankechat::Client;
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
    nonces: std::sync::Mutex<std::collections::HashSet<String>>,
}
impl RecordedProvider {
    pub fn new() -> Self {
        let fixtures: Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json")).unwrap();
        let scenario = fixtures["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|s| s["name"] == "listKnowledgeEntries-signed-limits")
            .unwrap()
            .clone();
        Self {
            scenario,
            calls: AtomicUsize::new(0),
            nonces: Default::default(),
        }
    }
    pub fn client(self: &Arc<Self>) -> Result<Arc<Client>, Box<dyn Error>> {
        let objects: Arc<dyn ObjectStore> = Arc::new(InMemoryObjectStore::new());
        let scope = Scope::new("tiankechat-tiankechat", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("tiankechat", "tiankechat"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(
                    json!({"app_id":"ap_REDACTED_APP_ID","app_secret":"tks_REDACTED_APP_SECRET"}),
                )?,
                expires_at: None,
                auth_method: "api_key".into(),
            },
        )?;
        let settings = serde_json::from_value(
            json!({"baseUrl":"https://chat.open-code.cn/","timeout":0, "maxResponseBytes":0}),
        )?;
        let entry = ConnectionConfiguration::new(
            "tiankechat",
            "tiankechat",
            "github.com/superdurable/dex-connectors-library/connectors/tiankechat/go",
            "tiankechat",
            settings,
        );
        let configurations = ConfigurationStore::new(objects.clone(), scope.clone())?;
        let (written, _) = configurations
            .write_configuration(0, &Configuration::new(scope.clone(), 1, vec![entry]))?;
        let snapshot = configurations.freeze_configuration(written.revision)?;
        let project = load_project_from_object_store(objects, scope, snapshot, None, None)?;
        Ok(Arc::new(Client::from_project_with_transport(
            &project,
            "tiankechat",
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
        assert_eq!(request.method, "GET");
        assert!(request.body.is_empty());
        assert_eq!(
            request.url,
            "https://chat.open-code.cn/api/openapi/knowledge?limit=10&page=2"
        );
        let header = |name: &str| {
            request
                .headers
                .iter()
                .find(|(k, _)| k.eq_ignore_ascii_case(name))
                .unwrap()
                .1
                .as_str()
        };
        assert_eq!(header("X-App-Id"), "ap_REDACTED_APP_ID");
        assert_eq!(header("Accept"), "application/json");
        let nonce = header("X-Nonce");
        assert_eq!(hex::decode(nonce).unwrap().len(), 16);
        assert!(self.nonces.lock().unwrap().insert(nonce.to_owned()));
        let timestamp = header("X-Timestamp");
        timestamp.parse::<i64>().unwrap();
        use hmac::{Hmac, Mac};
        use sha2::Sha256;
        let mut mac = Hmac::<Sha256>::new_from_slice(b"tks_REDACTED_APP_SECRET").unwrap();
        let canonical = [
            timestamp,
            nonce,
            "GET",
            "/api/openapi/knowledge?limit=10&page=2",
            "",
        ]
        .join("\n");
        mac.update(canonical.as_bytes());
        mac.verify_slice(&hex::decode(header("X-Signature")).unwrap())
            .unwrap();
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
