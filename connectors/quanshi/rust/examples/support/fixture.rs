// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_quanshi::Client;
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
    nonces: std::sync::Mutex<std::collections::BTreeSet<String>>,
}
impl RecordedProvider {
    pub fn new() -> Self {
        let fixtures: Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json")).unwrap();
        let scenario = fixtures["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|s| s["name"] == "listRooms-listed")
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
        let scope = Scope::new("quanshi-quanshi", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("quanshi", "quanshi"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(
                    json!({"app_id":"REDACTED_APP_ID","app_secret":"REDACTED_APP_SECRET"}),
                )?,
                expires_at: None,
                auth_method: "api_key".into(),
            },
        )?;
        let settings = serde_json::from_value(
            json!({"baseUrl":"https://openapi-beta.quanshicloud.com/","timeout":0, "maxResponseBytes":0}),
        )?;
        let entry = ConnectionConfiguration::new(
            "quanshi",
            "quanshi",
            "github.com/superdurable/dex-connectors-library/connectors/quanshi/go",
            "quanshi",
            settings,
        );
        let configurations = ConfigurationStore::new(objects.clone(), scope.clone())?;
        let (written, _) = configurations
            .write_configuration(0, &Configuration::new(scope.clone(), 1, vec![entry]))?;
        let snapshot = configurations.freeze_configuration(written.revision)?;
        let project = load_project_from_object_store(objects, scope, snapshot, None, None)?;
        Ok(Arc::new(Client::from_project_with_transport(
            &project,
            "quanshi",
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
        assert_eq!(
            request.url,
            format!(
                "https://openapi-beta.quanshicloud.com{}",
                exchange["path"].as_str().unwrap()
            )
        );
        assert_eq!(
            serde_json::from_slice::<Value>(&request.body).unwrap(),
            exchange["requestBody"]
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
        if is_token {
            let nonce = header("Nonce");
            assert_eq!(nonce.len(), 32);
            assert!(
                nonce
                    .bytes()
                    .all(|c| c.is_ascii_hexdigit() && !c.is_ascii_uppercase())
            );
            assert!(self.nonces.lock().unwrap().insert(nonce.to_owned()));
            assert_eq!(header("Appid"), "REDACTED_APP_ID");
            let time = header("Curtime");
            assert!(time.parse::<i64>().unwrap() > 0);
            let material = format!("REDACTED_APP_SECRET{nonce}{time}");
            let digest =
                ring::digest::digest(&ring::digest::SHA1_FOR_LEGACY_USE_ONLY, material.as_bytes());
            let checksum: String = digest.as_ref().iter().map(|b| format!("{b:02x}")).collect();
            assert_eq!(checksum, header("Checksum"));
        } else {
            assert_eq!(header("Token"), "REDACTED_ACCESS_TOKEN");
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
