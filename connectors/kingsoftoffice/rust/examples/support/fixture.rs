// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_kingsoftoffice::Client;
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
        let scope = Scope::new("kingsoftoffice-status", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("kingsoftoffice", "kingsoftoffice"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(
                    json!({"app_id":"AK123456","app_key":"sk098765"}),
                )?,
                expires_at: None,
                auth_method: "api_key".into(),
            },
        )?;
        let settings = serde_json::from_value(
            json!({"baseUrl":"https://kingsoftoffice-fixture.example","timeout":0, "maxResponseBytes":0,"requestSigningEnabled":true}),
        )?;
        let entry = ConnectionConfiguration::new(
            "kingsoftoffice",
            "kingsoftoffice",
            "github.com/superdurable/dex-connectors-library/connectors/kingsoftoffice/go",
            "kingsoftoffice",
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
                "kingsoftoffice",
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
        assert!(index < 5);
        let token_request = matches!(index, 0 | 3);
        let key = if index < 3 { "sk098765" } else { "rotated-key" };
        let exchange = &self.scenario["exchanges"][usize::from(!token_request)];
        assert_eq!(request.method, exchange["method"]);
        let (path, query) = request.url.split_once('?').unwrap_or((&request.url, ""));
        assert_eq!(
            path,
            format!(
                "https://kingsoftoffice-fixture.example{}",
                exchange["path"].as_str().unwrap()
            )
        );
        let headers: std::collections::BTreeMap<_, _> = request
            .headers
            .iter()
            .map(|(k, v)| (k.as_str(), v.as_str()))
            .collect();
        let mut response_body = exchange["body"].as_str().unwrap().to_string();
        if token_request {
            assert_eq!(
                request.body,
                format!("client_id=AK123456&client_secret={key}&grant_type=client_credentials")
                    .as_bytes()
            );
            assert_eq!(headers.len(), 2);
            assert_eq!(headers["Content-Type"], "application/x-www-form-urlencoded");
            if index == 3 {
                response_body = response_body.replace("synthetic-token", "new-token");
            }
        } else {
            assert_eq!(query, "page_size=100&page_token=cursor");
            assert!(request.body.is_empty());
            assert_eq!(
                headers["Authorization"],
                if index < 3 {
                    "Bearer synthetic-token"
                } else {
                    "Bearer new-token"
                }
            );
            assert_eq!(headers["Content-Type"], "application/json");
            let date = headers["X-Kso-Date"];
            assert!(httpdate::parse_http_date(date).is_ok());
            use hmac::Mac;
            let mut mac = hmac::Hmac::<sha2::Sha256>::new_from_slice(key.as_bytes()).unwrap();
            mac.update(
                format!(
                    "KSO-1GET/v7/drives/drive-1/files/0/children?{query}application/json{date}"
                )
                .as_bytes(),
            );
            assert_eq!(
                headers["X-Kso-Authorization"],
                format!("KSO-1 AK123456:{:x}", mac.finalize().into_bytes())
            );
        }
        assert_eq!(headers["Accept"], "application/json");
        let status = if index == 1 { 503 } else { 200 };
        Ok(ProviderHttpResponse::new(
            status,
            ResponseHeaders::new(vec![]),
            Box::new(std::io::Cursor::new(response_body.into_bytes())),
        ))
    }
}
