// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use axum::{
    Router,
    body::Bytes,
    http::{HeaderMap, Method, StatusCode, Uri},
    response::IntoResponse,
};
use dex_connector_basecamp::{ResourceActions, ResourceQueries};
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
    pub fn new(name: &str) -> Result<Self, Box<dyn Error>> {
        Self::with_creation_failures(name, 1, false)
    }
    pub fn with_creation_failures(
        name: &str,
        temporary_refusals: usize,
        unknown_creation: bool,
    ) -> Result<Self, Box<dyn Error>> {
        let fixtures: Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json")).unwrap();
        let scenario = fixtures["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|s| s["name"] == name)
            .unwrap()
            .clone();
        let listener = TcpListener::bind(("127.0.0.1", 0))?;
        listener.set_nonblocking(true)?;
        let base_url = format!("http://{}", listener.local_addr()?);
        let calls = Arc::new(AtomicUsize::new(0));
        let observed = calls.clone();
        let recorded = scenario["exchanges"][0].clone();
        let (shutdown, stop) = tokio::sync::oneshot::channel();
        let app = Router::new().fallback(
            move |method: Method, uri: Uri, headers: HeaderMap, body: Bytes| {
                let index = observed.fetch_add(1, Ordering::SeqCst);
                let exchange = recorded.clone();
                async move {
                    let headers_match = exchange["requestHeaders"].as_object().unwrap().iter().all(
                        |(key, values)| {
                            headers.get(key).and_then(|v| v.to_str().ok()) == values[0].as_str()
                        },
                    );
                    if method.as_str() != exchange["method"].as_str().unwrap()
                        || uri.path() != exchange["path"].as_str().unwrap()
                        || !headers_match
                        || uri.query().is_some()
                        || match exchange.get("requestBody") {
                            Some(expected) => {
                                serde_json::from_slice::<Value>(&body).as_ref().ok()
                                    != Some(expected)
                            }
                            None => !body.is_empty(),
                        }
                    {
                        return (StatusCode::BAD_REQUEST, "unexpected request").into_response();
                    }
                    if unknown_creation {
                        return (StatusCode::INTERNAL_SERVER_ERROR, "unconfirmed write")
                            .into_response();
                    }
                    if index < temporary_refusals {
                        return (StatusCode::SERVICE_UNAVAILABLE, "retry the request")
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
            calls,
            base_url,
            shutdown: Some(shutdown),
            server: Some(server),
        })
    }
    #[allow(dead_code)]
    pub fn client(&self) -> Result<ResourceQueries, Box<dyn Error>> {
        ResourceQueries::from_project(&self.project()?, "basecamp")
    }
    #[allow(dead_code)]
    pub fn actions(&self) -> Result<ResourceActions, Box<dyn Error>> {
        ResourceActions::from_project(&self.project()?, "basecamp")
    }
    fn project(&self) -> Result<LoadedProject, Box<dyn Error>> {
        let objects: Arc<dyn ObjectStore> = Arc::new(InMemoryObjectStore::new());
        let scope = Scope::new("basecamp-resources", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("basecamp", "basecamp"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(
                    json!({"oauth_client_id":"test-client","oauth_client_secret":"test-secret","access_token":"test-basecamp-token","refresh_token":"test-refresh"}),
                )?,
                expires_at: Some(dex_connectors_sdk::Rfc3339NanoTimestamp::from_system_time_utc(std::time::SystemTime::now()+std::time::Duration::from_secs(3600))),
                auth_method: "oauth2".into(),
            },
        )?;
        let settings = serde_json::from_value(
            json!({"apiBaseUrl": self.base_url,"timeout":0, "maxResponseBytes":0}),
        )?;
        let entry = ConnectionConfiguration::new(
            "basecamp",
            "basecamp",
            "github.com/superdurable/dex-connectors-library/connectors/basecamp/go",
            "basecamp",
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
            server.join().expect("loopback Basecamp provider");
        }
    }
}
