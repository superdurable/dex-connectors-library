// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_rongcloud::Client;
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
    nonces: std::sync::Mutex<std::collections::HashSet<String>>,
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
            .find(|s| s["name"] == "checkUserOnline-online")
            .unwrap()
            .clone();
        Self {
            scenario,
            nonces: Default::default(),
            calls: AtomicUsize::new(0),
        }
    }
    pub fn client(self: &Arc<Self>) -> Result<Arc<Client>, Box<dyn Error>> {
        let objects: Arc<dyn ObjectStore> = Arc::new(InMemoryObjectStore::new());
        let scope = Scope::new("rongcloud-presence", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("rongcloud", "rongcloud"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(
                    json!({"app_key":"REDACTED_APP_KEY","app_secret":"REDACTED_APP_SECRET"}),
                )?,
                expires_at: None,
                auth_method: "api_key".into(),
            },
        )?;
        let settings = serde_json::from_value(
            json!({"baseUrl":"https://fixture.example.test/", "timeout":0, "maxResponseBytes":0}),
        )?;
        let entry = ConnectionConfiguration::new(
            "rongcloud",
            "rongcloud",
            "github.com/superdurable/dex-connectors-library/connectors/rongcloud/go",
            "rongcloud",
            settings,
        );
        let configurations = ConfigurationStore::new(objects.clone(), scope.clone())?;
        let (written, _) = configurations
            .write_configuration(0, &Configuration::new(scope.clone(), 1, vec![entry]))?;
        let snapshot = configurations.freeze_configuration(written.revision)?;
        let project = load_project_from_object_store(objects, scope, snapshot, None, None)?;
        Ok(Arc::new(Client::from_project_with_transport(
            &project,
            "rongcloud",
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
        let exchange = &self.scenario["exchanges"][0];
        use sha1::{Digest, Sha1};
        assert_eq!(request.method, "POST");
        assert_eq!(
            request.url,
            format!(
                "https://fixture.example.test{}",
                exchange["path"].as_str().unwrap()
            )
        );
        assert_eq!(request.body, b"userId=user123");
        let header = |name: &str| {
            request
                .headers
                .iter()
                .find(|(k, _)| k.eq_ignore_ascii_case(name))
                .unwrap()
                .1
                .as_str()
        };
        assert_eq!(header("App-Key"), "REDACTED_APP_KEY");
        let nonce = header("Nonce");
        assert!(
            nonce.len() == 18
                && nonce
                    .bytes()
                    .all(|b| b.is_ascii_hexdigit() && !b.is_ascii_uppercase())
        );
        assert!(self.nonces.lock().unwrap().insert(nonce.to_owned()));
        let timestamp = header("Timestamp");
        assert!(timestamp.parse::<i64>().unwrap() > 0);
        assert_eq!(
            hex::encode(Sha1::digest(format!(
                "REDACTED_APP_SECRET{nonce}{timestamp}"
            ))),
            header("Signature")
        );
        let status = if self.calls.fetch_add(1, Ordering::SeqCst) == 0 {
            503
        } else {
            200
        };
        Ok(ProviderHttpResponse::new(
            status,
            ResponseHeaders::new(vec![]),
            Box::new(std::io::Cursor::new(
                exchange["body"].as_str().unwrap().as_bytes().to_vec(),
            )),
        ))
    }
}
