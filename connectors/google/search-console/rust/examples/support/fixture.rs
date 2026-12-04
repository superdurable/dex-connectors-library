// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use axum::{
    Router,
    body::Bytes,
    http::{HeaderMap, Method, StatusCode, Uri},
    response::IntoResponse,
};
use dex_connector_google_search_console::Client;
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
        let api_prefix = if scenario["operation"] == "inspectURL" {
            "/inspection"
        } else {
            "/sites"
        };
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
                        || uri
                            .path()
                            .strip_prefix(api_prefix)
                            .and_then(|p| {
                                percent_encoding::percent_decode_str(p).decode_utf8().ok()
                            })
                            .as_deref()
                            != exchange["path"].as_str()
                        || !headers_match
                        || {
                            let query: std::collections::BTreeMap<String, Vec<String>> =
                                form_urlencoded::parse(uri.query().unwrap_or_default().as_bytes())
                                    .fold(Default::default(), |mut out, (k, v)| {
                                        out.entry(k.into_owned()).or_default().push(v.into_owned());
                                        out
                                    });
                            serde_json::json!(query)
                                != exchange.get("query").cloned().unwrap_or_else(|| json!({}))
                        }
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
                    if index == 0 {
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
    pub fn client(&self) -> Result<Arc<Client>, Box<dyn Error>> {
        Ok(Arc::new(Client::from_project(
            &self.project()?,
            "google-search-console",
        )?))
    }
    fn project(&self) -> Result<LoadedProject, Box<dyn Error>> {
        let objects: Arc<dyn ObjectStore> = Arc::new(InMemoryObjectStore::new());
        let scope = Scope::new("google-search-console", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("google-search-console", "google-search-console"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(
                    json!({"oauth_client_id":"test-client","oauth_client_secret":"test-secret","access_token":"test-search-console-token","refresh_token":"test-refresh"}),
                )?,
                expires_at: Some(dex_connectors_sdk::Rfc3339NanoTimestamp::from_system_time_utc(std::time::SystemTime::now()+std::time::Duration::from_secs(3600))),
                auth_method: "oauth2".into(),
            },
        )?;
        let settings = serde_json::from_value(
            json!({"baseUrl":format!("{}/sites",self.base_url),"inspectionBaseUrl":format!("{}/inspection",self.base_url)}),
        )?;
        let entry = ConnectionConfiguration::new(
            "google-search-console",
            "google-search-console",
            "github.com/superdurable/dex-connectors-library/connectors/google/search-console/go",
            "google-search-console",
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
            server
                .join()
                .expect("loopback Google Search Console provider");
        }
    }
}
