// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use axum::{
    Router,
    body::Bytes,
    http::{HeaderMap, Method, StatusCode, Uri},
    response::IntoResponse,
};
use dex_connector_elastic_elasticsearch::Client;
use dex_connectors_sdk::projectconfig::*;
use serde_json::{Value, json};
use std::{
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
    pub calls: Arc<AtomicUsize>,
    base_url: String,
    shutdown: Option<tokio::sync::oneshot::Sender<()>>,
    server: Option<JoinHandle<()>>,
}
impl RecordedProvider {
    pub fn new(operation: &str) -> Result<Self, Box<dyn Error>> {
        let fixtures: Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json")).unwrap();
        let scenario = fixtures["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|s| {
                s["operation"] == operation
                    && matches!(
                        s["expected"]["branch"].as_str(),
                        Some("created" | "updated" | "present" | "absent" | "indexed" | "found")
                    )
            })
            .unwrap()
            .clone();
        let listener = TcpListener::bind(("127.0.0.1", 0))?;
        listener.set_nonblocking(true)?;
        let base_url = format!("http://{}", listener.local_addr()?);
        let calls = Arc::new(AtomicUsize::new(0));
        let observed = calls.clone();
        let recorded = scenario["exchanges"][0].clone();
        let (shutdown, stop) = tokio::sync::oneshot::channel();
        let previous = Arc::new(std::sync::Mutex::new(None::<Vec<u8>>));
        let server = std::thread::spawn(move || {
            tokio::runtime::Builder::new_current_thread()
                .enable_all()
                .build()
                .unwrap()
                .block_on(async move {
                    let app = Router::new().fallback(
                        move |method: Method, uri: Uri, headers: HeaderMap, body: Bytes| {
                            let recorded = recorded.clone();
                            let observed = observed.clone();
                            let previous = previous.clone();
                            async move {
                                let query: std::collections::BTreeMap<String, Vec<String>> =
                                    parameters(uri.query().unwrap_or("").as_bytes());
                                let header_match =
                                    recorded["requestHeaders"].as_object().unwrap().iter().all(
                                        |(name, values)| {
                                            headers.get(name).and_then(|v| v.to_str().ok())
                                                == values[0].as_str()
                                        },
                                    );
                                let valid = method.as_str() == recorded["method"].as_str().unwrap()
                                    && uri.path() == recorded["path"].as_str().unwrap()
                                    && (recorded.get("query").map_or_else(
                                        || query.is_empty(),
                                        |expected| json!(query) == *expected,
                                    ))
                                    && header_match
                                    && body_matches(&body, &recorded);
                                if !valid {
                                    return (StatusCode::BAD_REQUEST, String::new())
                                        .into_response();
                                }
                                {
                                    let mut previous = previous.lock().unwrap();
                                    if previous.as_ref().is_some_and(|old| old != body.as_ref()) {
                                        return (StatusCode::BAD_REQUEST, String::new())
                                            .into_response();
                                    }
                                    *previous = Some(body.to_vec());
                                }
                                let attempt = observed.fetch_add(1, Ordering::SeqCst);
                                if attempt == 0 {
                                    (StatusCode::SERVICE_UNAVAILABLE, String::new()).into_response()
                                } else {
                                    (
                                        StatusCode::from_u16(
                                            recorded["status"].as_u64().unwrap() as u16
                                        )
                                        .unwrap(),
                                        recorded["body"].as_str().unwrap().to_owned(),
                                    )
                                        .into_response()
                                }
                            }
                        },
                    );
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
            calls,
            base_url,
            shutdown: Some(shutdown),
            server: Some(server),
        })
    }
    pub fn client(&self) -> Result<Arc<Client>, Box<dyn Error>> {
        Ok(Arc::new(Client::from_project(
            &self.project()?,
            "elasticsearch",
        )?))
    }
    fn project(&self) -> Result<LoadedProject, Box<dyn Error>> {
        let objects: Arc<dyn ObjectStore> = Arc::new(InMemoryObjectStore::new());
        let scope = Scope::new("elasticsearch", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("elasticsearch", "elasticsearch"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(
                    json!({"username":"dex_reader","password":"fake-password"}),
                )?,
                expires_at: None,
                auth_method: "api_key".into(),
            },
        )?;
        let settings = serde_json::from_value(json!({"clusterUrl":self.base_url}))?;
        let entry = ConnectionConfiguration::new(
            "elasticsearch",
            "elasticsearch",
            "github.com/superdurable/dex-connectors-library/connectors/elastic/elasticsearch/go",
            "elasticsearch",
            settings,
        );
        let configurations = ConfigurationStore::new(objects.clone(), scope.clone())?;
        let (written, _) = configurations
            .write_configuration(0, &Configuration::new(scope.clone(), 1, vec![entry]))?;
        let snapshot = configurations.freeze_configuration(written.revision)?;
        let project = load_project_from_object_store(objects, scope, snapshot, None, None)?;
        Ok(project)
    }
}

impl Drop for RecordedProvider {
    fn drop(&mut self) {
        if let Some(shutdown) = self.shutdown.take() {
            let _ = shutdown.send(());
        }
        if let Some(server) = self.server.take() {
            server.join().expect("loopback Elasticsearch provider");
        }
    }
}

fn parameters(raw: &[u8]) -> std::collections::BTreeMap<String, Vec<String>> {
    let mut pairs = std::collections::BTreeMap::<String, Vec<String>>::new();
    for (name, value) in form_urlencoded::parse(raw) {
        pairs
            .entry(name.into_owned())
            .or_default()
            .push(value.into_owned());
    }
    pairs
}

fn body_matches(body: &[u8], recorded: &Value) -> bool {
    match recorded.get("requestBody") {
        Some(expected) => {
            serde_json::from_slice::<Value>(body).is_ok_and(|value| value == *expected)
        }
        None => body.is_empty(),
    }
}
