// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_zego::Client;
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
            .find(|s| s["name"] == "getRoomUserCount-success")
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
        let scope = Scope::new("zego-presence", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("zego", "zego"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(
                    json!({"appId":"12345","serverSecret":"test-secret"}),
                )?,
                expires_at: None,
                auth_method: "api_key".into(),
            },
        )?;
        let settings = serde_json::from_value(json!({ "timeout":0, "maxResponseBytes":0}))?;
        let entry = ConnectionConfiguration::new(
            "zego",
            "zego",
            "github.com/superdurable/dex-connectors-library/connectors/zego/go",
            "zego",
            settings,
        );
        let configurations = ConfigurationStore::new(objects.clone(), scope.clone())?;
        let (written, _) = configurations
            .write_configuration(0, &Configuration::new(scope.clone(), 1, vec![entry]))?;
        let snapshot = configurations.freeze_configuration(written.revision)?;
        let project = load_project_from_object_store(objects, scope, snapshot, None, None)?;
        Ok(Arc::new(Client::from_project_with_transport(
            &project,
            "zego",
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
        use md5::{Digest, Md5};
        assert_eq!(request.method, "GET");
        let encoded = request
            .url
            .strip_prefix("https://zim-api.zego.im/?")
            .unwrap();
        let query: std::collections::HashMap<_, _> =
            form_urlencoded::parse(encoded.as_bytes()).collect();
        let nonce = &query["SignatureNonce"];
        assert_eq!(nonce.len(), 16);
        assert!(self.nonces.lock().unwrap().insert(nonce.to_string()));
        assert_eq!(query["RoomId"], "room-1");
        assert_eq!(query["Limit"], "1");
        assert_eq!(
            query["Signature"],
            hex::encode(Md5::digest(format!(
                "12345{nonce}test-secret{}",
                query["Timestamp"]
            )))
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
