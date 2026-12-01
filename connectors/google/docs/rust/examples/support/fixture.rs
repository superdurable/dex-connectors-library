// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use axum::{
    Router,
    body::Bytes,
    http::{HeaderMap, Method, StatusCode, Uri},
    response::IntoResponse,
};
use dex_connector_google_docs::DocsClient;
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
        let mut scenario = fixtures["scenarios"]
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
        let mut recorded = scenario["exchanges"].as_array().unwrap().clone();
        if name == "get_read" {
            let mut unavailable = recorded[0].clone();
            unavailable["status"] = json!(503);
            recorded.insert(0, unavailable);
        } else if name == "append_appended" {
            // Drive applied the update, but the caller received a truncated response.
            recorded[1]["body"] = json!("{");
            let mut reread = recorded[0].clone();
            let mut doc: Value = serde_json::from_str(reread["body"].as_str().unwrap())?;
            doc["revisionId"] = json!("rev-2");
            let paragraph = &mut doc["tabs"][0]["documentTab"]["body"]["content"][1];
            let updated = format!(
                "{}{}\n",
                paragraph["paragraph"]["elements"][0]["textRun"]["content"]
                    .as_str()
                    .unwrap(),
                scenario["input"]["text"].as_str().unwrap()
            );
            paragraph["endIndex"] = json!(updated.encode_utf16().count() + 1);
            paragraph["paragraph"]["elements"][0]["textRun"]["content"] = json!(updated);
            reread["body"] = json!(doc.to_string());
            recorded.push(reread);
            scenario["expected"]["output"]["wasAlreadyApplied"] = json!(true);
        }
        let is_create = name == "create_created";
        let creation_key = Arc::new(std::sync::Mutex::new(String::new()));
        if is_create {
            // Drive accepts a metadata-only create, but its response omits the MIME type.
            let file: Value = serde_json::from_str(recorded[1]["body"].as_str().unwrap())?;
            scenario["input"]
                .as_object_mut()
                .unwrap()
                .remove("initialText");
            scenario["expected"]["output"]["isFromEarlierAttempt"] = json!(true);
            recorded[1]["path"] = json!("/drive/v3/files");
            recorded[1]["query"]
                .as_object_mut()
                .unwrap()
                .remove("uploadType");
            recorded[1]["requestHeaders"]["Content-Type"] =
                json!(["application/json; charset=UTF-8"]);
            recorded[1]["requestBody"] = json!({"appProperties":{"dexIdempotencyKey":""},"name":file["name"],"parents":file["parents"],"mimeType":file["mimeType"]});
            recorded[1]["body"] = json!(json!({"id":file["id"]}).to_string());
            recorded.push(recorded[0].clone());
            let mut recovered = recorded[0].clone();
            recovered["path"] = json!(format!("/drive/v3/files/{}", file["id"].as_str().unwrap()));
            recovered["query"] = recorded[1]["query"].clone();
            recovered["body"] = json!(file.to_string());
            recorded.push(recovered);
        }
        let (shutdown, stop) = tokio::sync::oneshot::channel();
        let app = Router::new().fallback(
            move |method: Method, uri: Uri, headers: HeaderMap, body: Bytes| {
                let index = observed.fetch_add(1, Ordering::SeqCst);
                let exchange = recorded.get(index).cloned();
                let creation_key = creation_key.clone();
                async move {
                    let Some(mut exchange) = exchange else {
                        return (StatusCode::BAD_REQUEST, "unexpected additional request")
                            .into_response();
                    };
                    if is_create {
                        let mut key = creation_key.lock().unwrap();
                        if index == 0 {
                            let query =
                                form_urlencoded::parse(uri.query().unwrap_or_default().as_bytes())
                                    .find(|(name, _)| name == "q")
                                    .map(|(_, value)| value.into_owned())
                                    .unwrap_or_default();
                            let prefix = "appProperties has { key='dexIdempotencyKey' and value='";
                            let Some(id) = query
                                .strip_prefix(prefix)
                                .and_then(|rest| rest.strip_suffix("' }"))
                                .filter(|id| uuid::Uuid::parse_str(id).is_ok())
                            else {
                                return (StatusCode::BAD_REQUEST, "invalid call ID")
                                    .into_response();
                            };
                            *key = id.to_owned();
                        }
                        if index == 0 || index == 2 {
                            exchange["query"]["q"] = json!([format!(
                                "appProperties has {{ key='dexIdempotencyKey' and value='{}' }}",
                                *key
                            )]);
                        }
                        if index == 1 {
                            exchange["requestBody"]["appProperties"]["dexIdempotencyKey"] =
                                json!(*key);
                        }
                    }
                    let headers_match = exchange["requestHeaders"].as_object().unwrap().iter().all(
                        |(key, values)| {
                            headers.get(key).and_then(|v| v.to_str().ok()) == values[0].as_str()
                        },
                    );
                    if method.as_str() != exchange["method"].as_str().unwrap()
                        || uri.path() != exchange["path"].as_str().unwrap()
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
    pub fn client(&self) -> Result<DocsClient, Box<dyn Error>> {
        DocsClient::from_project(&self.project()?, "google-docs-policies")
    }
    fn project(&self) -> Result<LoadedProject, Box<dyn Error>> {
        let objects: Arc<dyn ObjectStore> = Arc::new(InMemoryObjectStore::new());
        let scope = Scope::new("google-docs", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("google-docs", "google-docs-policies"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(
                    json!({"oauth_client_id":"test-client","oauth_client_secret":"test-secret","access_token":"docs-token-SENTINEL","refresh_token":"test-refresh"}),
                )?,
                expires_at: Some(dex_connectors_sdk::Rfc3339NanoTimestamp::from_system_time_utc(std::time::SystemTime::now()+std::time::Duration::from_secs(3600))),
                auth_method: "oauth2".into(),
            },
        )?;
        let settings = serde_json::from_value(
            json!({"docsEndpoint":self.base_url,"driveEndpoint":self.base_url,"maxTextBytes":1048576,"maxResponseBytes":1048576}),
        )?;
        let entry = ConnectionConfiguration::new(
            "google-docs",
            "google-docs-policies",
            "github.com/superdurable/dex-connectors-library/connectors/google/docs/go",
            "google",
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
            server.join().expect("loopback Google Docs provider");
        }
    }
}
