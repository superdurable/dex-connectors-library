// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use axum::{
    Router,
    body::Bytes,
    http::{HeaderMap, Method, StatusCode, Uri},
    response::IntoResponse,
};
use dex_connector_qingcloud::Client;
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
    pub fn new() -> Result<Self, Box<dyn Error>> {
        let fixtures: Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json")).unwrap();
        let scenario = fixtures["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|s| s["name"] == "describeZones-max-count")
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
                    let query: std::collections::BTreeMap<_, _> =
                        form_urlencoded::parse(uri.query().unwrap_or_default().as_bytes())
                            .collect();
                    let field = |key: &str| query.get(key).map(|v| v.as_ref()).unwrap_or("");
                    if method != Method::GET
                        || uri.path() != "/iaas/"
                        || !body.is_empty()
                        || headers.get("Accept").and_then(|v| v.to_str().ok())
                            != Some("application/json")
                        || field("action") != "DescribeZones"
                        || field("access_key_id") != "REDACTED_QINGCLOUD_ACCESS_KEY"
                        || field("signature").is_empty()
                        || field("time_stamp").is_empty()
                    {
                        return (StatusCode::BAD_REQUEST, "unexpected DescribeZones request")
                            .into_response();
                    }
                    if index == 0 {
                        return (StatusCode::SERVICE_UNAVAILABLE, "retry the request")
                            .into_response();
                    }
                    (
                        StatusCode::OK,
                        exchange["body"].as_str().unwrap().to_owned(),
                    )
                        .into_response()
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
    pub fn client(&self) -> Result<Arc<Client>, Box<dyn Error>> {
        Ok(Arc::new(Client::from_project(
            &self.project()?,
            "qingcloud",
        )?))
    }
    fn project(&self) -> Result<LoadedProject, Box<dyn Error>> {
        let objects: Arc<dyn ObjectStore> = Arc::new(InMemoryObjectStore::new());
        let scope = Scope::new("qingcloud", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("qingcloud", "qingcloud"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(
                    json!({"accessKeyId":"REDACTED_QINGCLOUD_ACCESS_KEY","secretAccessKey":"REDACTED_QINGCLOUD_SECRET"}),
                )?,
                expires_at:None,
                auth_method:"api_key".into(),
            },
        )?;
        let settings = serde_json::from_value(
            json!({"baseUrl":self.base_url,"timeout":0,"maxResponseBytes":0}),
        )?;
        let entry = ConnectionConfiguration::new(
            "qingcloud",
            "qingcloud",
            "github.com/superdurable/dex-connectors-library/connectors/qingcloud/go",
            "qingcloud",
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
            // A stopped server has already dropped its receiver.
            let _ = shutdown.send(());
        }
        if let Some(server) = self.server.take() {
            server.join().expect("loopback QingCloud provider");
        }
    }
}
