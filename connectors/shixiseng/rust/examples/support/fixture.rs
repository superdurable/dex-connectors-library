// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_shixiseng::Client;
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
            .find(|s| s["name"] == "listIndustries-mixed-case")
            .unwrap()
            .clone();
        Self {
            scenario,
            calls: AtomicUsize::new(0),
        }
    }
    pub fn client(self: &Arc<Self>) -> Result<Arc<Client>, Box<dyn Error>> {
        let objects: Arc<dyn ObjectStore> = Arc::new(InMemoryObjectStore::new());
        let scope = Scope::new("shixiseng-industries", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("shixiseng", "shixiseng"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(
                    json!({"appID":"merchant-id","appSecret":"merchant-secret"}),
                )?,
                expires_at: None,
                auth_method: "api_key".into(),
            },
        )?;
        let settings = serde_json::from_value(json!({"timeout":0, "maxResponseBytes":0}))?;
        let entry = ConnectionConfiguration::new(
            "shixiseng",
            "shixiseng",
            "github.com/superdurable/dex-connectors-library/connectors/shixiseng/go",
            "shixiseng",
            settings,
        );
        let configurations = ConfigurationStore::new(objects.clone(), scope.clone())?;
        let (written, _) = configurations
            .write_configuration(0, &Configuration::new(scope.clone(), 1, vec![entry]))?;
        let snapshot = configurations.freeze_configuration(written.revision)?;
        let project = load_project_from_object_store(objects, scope, snapshot, None, None)?;
        Ok(Arc::new(Client::from_project_with_transport(
            &project,
            "shixiseng",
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
        assert_eq!(request.method, "GET");
        use base64::Engine;
        let header = request
            .headers
            .iter()
            .find(|(key, _)| key == "Authorization")
            .expect("merchant authorization");
        let token = base64::engine::general_purpose::STANDARD
            .decode(&header.1)
            .unwrap();
        let text = std::str::from_utf8(&token).unwrap();
        let time = text
            .strip_prefix("merchant-id:")
            .unwrap()
            .parse::<i64>()
            .unwrap();
        let signature = format!(
            "{:X}",
            md5::compute(format!("merchant-idmerchant-secret{time}"))
        );
        assert_eq!(
            request.url,
            format!("https://open.shixiseng.com/industry/list?sign={signature}")
        );
        assert!(
            request
                .headers
                .iter()
                .any(|(key, value)| key == "Accept" && value == "text/html")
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
