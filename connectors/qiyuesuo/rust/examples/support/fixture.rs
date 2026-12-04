// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_qiyuesuo::Client;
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
    pub fn new(name: &str) -> Self {
        let fixtures: Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json")).unwrap();
        let scenario = fixtures["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|s| s["name"] == name)
            .unwrap()
            .clone();
        Self {
            scenario,
            calls: AtomicUsize::new(0),
        }
    }
    pub fn client(self: &Arc<Self>) -> Result<(Arc<Client>, ConnectionStore), Box<dyn Error>> {
        let objects: Arc<dyn ObjectStore> = Arc::new(InMemoryObjectStore::new());
        let scope = Scope::new("qiyuesuo-status", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("qiyuesuo", "qiyuesuo"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(
                    json!({"app_token":"app-token","app_secret":"app-secret"}),
                )?,
                expires_at: None,
                auth_method: "api_key".into(),
            },
        )?;
        let settings = serde_json::from_value(
            json!({"baseUrl":"https://openapi.qiyuesuo.com","timeout":0, "maxResponseBytes":0}),
        )?;
        let entry = ConnectionConfiguration::new(
            "qiyuesuo",
            "qiyuesuo",
            "github.com/superdurable/dex-connectors-library/connectors/qiyuesuo/go",
            "qiyuesuo",
            settings,
        );
        let configurations = ConfigurationStore::new(objects.clone(), scope.clone())?;
        let (written, _) = configurations
            .write_configuration(0, &Configuration::new(scope.clone(), 1, vec![entry]))?;
        let snapshot = configurations.freeze_configuration(written.revision)?;
        let project = load_project_from_object_store(objects, scope, snapshot, None, None)?;
        Ok((
            Arc::new(Client::from_project_with_transport(
                &project,
                "qiyuesuo",
                self.clone(),
            )?),
            connections,
        ))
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
        assert_eq!(
            request.url,
            format!(
                "https://openapi.qiyuesuo.com{}?selectLimit={}&selectOffset={}",
                exchange["path"].as_str().unwrap(),
                self.scenario["input"]["limit"],
                self.scenario["input"]["offset"]
            )
        );
        let headers: std::collections::BTreeMap<_, _> = request
            .headers
            .iter()
            .map(|(key, value)| (key.as_str(), value.as_str()))
            .collect();
        let secret = if index < 2 {
            "app-secret"
        } else {
            "rotated-key"
        };
        use md5::{Digest, Md5};
        let material = format!(
            "{}{secret}{}{}",
            headers["X-Qys-Open-Accesstoken"],
            headers["X-Qys-Open-Timestamp"],
            headers["X-Qys-Open-Nonce"]
        );
        assert_eq!(
            headers["X-Qys-Open-Signature"],
            format!("{:x}", Md5::digest(material.as_bytes()))
        );
        let status = if index == 0 { 503 } else { 200 };
        let response_body = exchange["body"].as_str().unwrap();
        Ok(ProviderHttpResponse::new(
            status,
            ResponseHeaders::new(vec![]),
            Box::new(std::io::Cursor::new(response_body.as_bytes().to_vec())),
        ))
    }
}
