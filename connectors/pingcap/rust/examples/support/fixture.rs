// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use axum::{
    Router,
    body::Bytes,
    http::{HeaderMap, Method, StatusCode, Uri},
    response::IntoResponse,
};
use dex_connector_pingcap::Client;
use dex_connectors_sdk::projectconfig::*;
use serde_json::{Value, json};
use std::{
    collections::BTreeMap,
    error::Error,
    net::TcpListener,
    sync::{
        Arc,
        atomic::{AtomicUsize, Ordering},
    },
    thread::JoinHandle,
};

pub struct RecordedProvider {
    pub scenario: Value,
    pub retry_scenario: Value,
    pub calls: Arc<AtomicUsize>,
    base_url: String,
    shutdown: Option<tokio::sync::oneshot::Sender<()>>,
    server: Option<JoinHandle<()>>,
}
impl RecordedProvider {
    pub fn new(name: &str) -> Result<Self, Box<dyn Error>> {
        let fixtures: Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json")).unwrap();
        let scenario = fixtures["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|s| s["name"] == name)
            .unwrap()
            .clone();
        let retry_scenario = fixtures["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|s| s["name"] == "listProjects-sha-session")
            .unwrap()
            .clone();
        let listener = TcpListener::bind(("127.0.0.1", 0))?;
        listener.set_nonblocking(true)?;
        let base_url = format!("http://{}", listener.local_addr()?);
        let calls = Arc::new(AtomicUsize::new(0));
        let observed = calls.clone();
        let exchanges = [
            scenario["exchanges"][0].clone(),
            scenario["exchanges"][1].clone(),
            retry_scenario["exchanges"][0].clone(),
            retry_scenario["exchanges"][1].clone(),
        ];
        let (shutdown, stop) = tokio::sync::oneshot::channel();
        let app = Router::new().fallback(
            move |method: Method, uri: Uri, headers: HeaderMap, body: Bytes| {
                let index = observed.fetch_add(1, Ordering::SeqCst);
                let exchange = exchanges[index].clone();
                async move {
                    let headers_match = exchange["requestHeaders"].as_object().unwrap().iter().all(
                        |(key, values)| {
                            headers.get(key).and_then(|v| v.to_str().ok()) == values[0].as_str()
                        },
                    );
                    let params: BTreeMap<String, Vec<String>> = form_urlencoded::parse(
                        uri.query().unwrap_or("").as_bytes(),
                    )
                    .fold(BTreeMap::new(), |mut map, (key, value)| {
                        map.entry(key.into_owned())
                            .or_default()
                            .push(value.into_owned());
                        map
                    });
                    if method != Method::GET
                        || uri.path() != exchange["path"].as_str().unwrap()
                        || !headers_match
                        || json!(params) != exchange["query"]
                        || !body.is_empty()
                    {
                        return (StatusCode::BAD_REQUEST, "unexpected request").into_response();
                    }
                    if index % 2 == 0 && headers.contains_key("Authorization") {
                        return (StatusCode::BAD_REQUEST, "unexpected authorization")
                            .into_response();
                    }
                    if index == 1 {
                        return (StatusCode::SERVICE_UNAVAILABLE, "retry the complete query")
                            .into_response();
                    }
                    let mut reply = (
                        StatusCode::from_u16(exchange["status"].as_u64().unwrap() as u16).unwrap(),
                        exchange["body"].as_str().unwrap().to_owned(),
                    )
                        .into_response();
                    for (key, value) in exchange["headers"].as_object().unwrap() {
                        reply.headers_mut().insert(
                            axum::http::HeaderName::from_bytes(key.as_bytes()).unwrap(),
                            value.as_str().unwrap().parse().unwrap(),
                        );
                    }
                    reply
                }
            },
        );
        let server = std::thread::spawn(move || {
            let executor = tokio::runtime::Builder::new_current_thread()
                .enable_all()
                .build()
                .unwrap();
            executor.block_on(async {
                axum::serve(tokio::net::TcpListener::from_std(listener).unwrap(), app)
                    .with_graceful_shutdown(async {
                        let _ = stop.await;
                    })
                    .await
                    .unwrap();
            });
        });
        Ok(Self {
            scenario,
            retry_scenario,
            calls,
            base_url,
            shutdown: Some(shutdown),
            server: Some(server),
        })
    }
    pub fn client(&self) -> Result<Arc<Client>, Box<dyn Error>> {
        let objects: Arc<dyn ObjectStore> = Arc::new(InMemoryObjectStore::new());
        let scope = Scope::new("pingcap-pingcap", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("pingcap", "pingcap"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(
                    json!({"public_key": "test-public-key", "private_key": "test-private-key"}),
                )?,
                expires_at: None,
                auth_method: "api_key".into(),
            },
        )?;
        let settings = serde_json::from_value(
            json!({"baseUrl": self.base_url,"timeout":0, "maxResponseBytes":0}),
        )?;
        let entry = ConnectionConfiguration::new(
            "pingcap",
            "pingcap",
            "github.com/superdurable/dex-connectors-library/connectors/pingcap/go",
            "pingcap",
            settings,
        );
        let configurations = ConfigurationStore::new(objects.clone(), scope.clone())?;
        let (written, _) = configurations
            .write_configuration(0, &Configuration::new(scope.clone(), 1, vec![entry]))?;
        let snapshot = configurations.freeze_configuration(written.revision)?;
        let project = load_project_from_object_store(objects, scope, snapshot, None, None)?;
        Ok(Arc::new(Client::from_project(&project, "pingcap")?))
    }
}

impl Drop for RecordedProvider {
    fn drop(&mut self) {
        if let Some(shutdown) = self.shutdown.take() {
            let _ = shutdown.send(());
        }
        if let Some(server) = self.server.take() {
            server.join().expect("loopback PingCAP provider");
        }
    }
}
