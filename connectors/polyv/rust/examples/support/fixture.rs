// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_polyv::Client;
use dex_connectors_sdk::{
    projectconfig::*,
    providerhttp::{AddressPolicy, ProviderHttpClient},
};
use std::{error::Error, sync::Arc, thread, time::Duration};
use tiny_http::{Response, Server, StatusCode};

pub struct RecordedProviderServer {
    pub input: serde_json::Value,
    pub expected: serde_json::Value,
    origin: String,
    server: thread::JoinHandle<()>,
}
impl RecordedProviderServer {
    pub fn start(operation: &'static str) -> Result<Self, Box<dyn Error>> {
        let listener = Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
        let origin = format!("http://{}", listener.server_addr());
        let recorded: serde_json::Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json"))?;
        let name = format!("{operation}-exact-identifiers");
        let scenario = recorded["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|s| s["name"] == name)
            .unwrap();
        let input = scenario["input"].clone();
        let expected = scenario["expected"]["output"].clone();
        let body = scenario["exchanges"][0]["body"]
            .as_str()
            .unwrap()
            .to_owned();
        let server = thread::spawn(move || {
            for attempt in 1..=2 {
                let req = listener
                    .recv_timeout(Duration::from_secs(40))
                    .unwrap()
                    .expect("provider request");
                assert_eq!(req.method(), &tiny_http::Method::Get);
                let (path, query) = req.url().split_once('?').unwrap();
                assert_eq!(path, "/live/v3/user/channels");
                let params: std::collections::BTreeMap<_, _> =
                    form_urlencoded::parse(query.as_bytes()).collect();
                assert_eq!(params.len(), 3);
                assert_eq!(params["appId"], "testappid");
                let timestamp = params["timestamp"].parse::<i64>().unwrap();
                let digest = md5::compute(format!(
                    "test-polyv-secretappIdtestappidtimestamp{timestamp}test-polyv-secret"
                ));
                assert_eq!(params["sign"], format!("{digest:X}"));
                assert!(
                    req.headers()
                        .iter()
                        .any(|header| header.field.equiv("Accept")
                            && header.value.as_str() == "application/json")
                );
                let status = if attempt == 1 { 503 } else { 200 };
                req.respond(
                    Response::from_string(body.clone()).with_status_code(StatusCode(status)),
                )
                .unwrap();
            }
        });
        Ok(Self {
            origin,
            server,
            expected,
            input,
        })
    }
    pub fn client(&self) -> Result<Arc<Client>, Box<dyn Error>> {
        let objects: Arc<dyn ObjectStore> = Arc::new(InMemoryObjectStore::new());
        let scope = Scope::new("polyv-channels", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("polyv", "polyv"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(
                    serde_json::json!({"app_id": "testappid", "app_secret": "test-polyv-secret"}),
                )?,
                expires_at: None,
                auth_method: "api_key".into(),
            },
        )?;
        let settings =
            serde_json::from_value(serde_json::json!({"timeout":0, "maxResponseBytes":0}))?;
        let entry = ConnectionConfiguration::new(
            "polyv",
            "polyv",
            "github.com/superdurable/dex-connectors-library/connectors/polyv/go",
            "polyv",
            settings,
        );
        let configurations = ConfigurationStore::new(objects.clone(), scope.clone())?;
        let (written, _) = configurations
            .write_configuration(0, &Configuration::new(scope.clone(), 1, vec![entry]))?;
        let snapshot = configurations.freeze_configuration(written.revision)?;
        let project = load_project_from_object_store(objects, scope, snapshot, None, None)?;
        Ok(Arc::new(Client::from_project_with_transport(
            &project,
            "polyv",
            Arc::new(LoopbackProvider {
                origin: self.origin.clone(),
                http: ProviderHttpClient::new(
                    Duration::from_secs(10),
                    AddressPolicy::PrivateNetworkHttp,
                )?,
            }),
        )?))
    }
    pub fn verify(self) {
        self.server.join().expect("Polyv provider assertions");
    }
}

struct LoopbackProvider {
    origin: String,
    http: ProviderHttpClient,
}
impl dex_connectors_sdk::providerhttp::ProviderHttpTransport for LoopbackProvider {
    fn send(
        &self,
        request: &dex_connectors_sdk::providerhttp::ProviderHttpRequest,
        timeout: Duration,
    ) -> Result<
        dex_connectors_sdk::providerhttp::ProviderHttpResponse,
        dex_connectors_sdk::providerhttp::ProviderHttpError,
    > {
        let path = request
            .url
            .strip_prefix("https://api.polyv.net/")
            .expect("official origin");
        let mut local = request.clone();
        local.url = format!("{}/{path}", self.origin);
        self.http.send_traced_within(&local, timeout)
    }
}
