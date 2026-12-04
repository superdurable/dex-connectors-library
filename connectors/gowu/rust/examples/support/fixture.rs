// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_gowu::Client;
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
            .find(|s| s["name"] == "getAccessClient-found")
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
        let scope = Scope::new("gowu-gowu", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("gowu", "gowu"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(
                    json!({"app_key":"REDACTED_GOWU_APP_KEY","app_secret":"REDACTED_GOWU_SECRET"}),
                )?,
                expires_at: None,
                auth_method: "api_key".into(),
            },
        )?;
        let settings = serde_json::from_value(
            json!({"baseUrl":"https://api.gowu.net/","timeout":0, "maxResponseBytes":0}),
        )?;
        let entry = ConnectionConfiguration::new(
            "gowu",
            "gowu",
            "github.com/superdurable/dex-connectors-library/connectors/gowu/go",
            "gowu",
            settings,
        );
        let configurations = ConfigurationStore::new(objects.clone(), scope.clone())?;
        let (written, _) = configurations
            .write_configuration(0, &Configuration::new(scope.clone(), 1, vec![entry]))?;
        let snapshot = configurations.freeze_configuration(written.revision)?;
        let project = load_project_from_object_store(objects, scope, snapshot, None, None)?;
        Ok(Arc::new(Client::from_project_with_transport(
            &project,
            "gowu",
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
        assert_eq!(request.url, "https://api.gowu.net/v1/access-clients/me");
        let header = |name: &str| {
            request
                .headers
                .iter()
                .find(|(k, _)| k.eq_ignore_ascii_case(name))
                .unwrap()
                .1
                .as_str()
        };
        assert_eq!(header("X-App-Key"), "REDACTED_GOWU_APP_KEY");
        assert_eq!(header("X-Sign-Version"), "2");
        assert_eq!(header("Accept"), "application/json");
        let nonce = header("X-Nonce");
        assert_eq!(hex::decode(nonce).unwrap().len(), 16);
        assert!(self.nonces.lock().unwrap().insert(nonce.to_owned()));
        let timestamp = header("X-Timestamp");
        timestamp.parse::<i64>().unwrap();
        use hmac::{Hmac, Mac};
        use sha2::{Digest, Sha256};
        let mut mac = Hmac::<Sha256>::new_from_slice(b"REDACTED_GOWU_SECRET").unwrap();
        let empty_hash = hex::encode(Sha256::digest([]));
        let canonical = [
            "OCP-SIGN-V2",
            timestamp,
            nonce,
            "GET",
            "/v1/access-clients/me",
            "",
            &empty_hash,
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
