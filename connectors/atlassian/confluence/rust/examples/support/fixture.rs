// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use axum::{
    Router,
    body::Bytes,
    http::{HeaderMap, Method, StatusCode, Uri},
    response::IntoResponse,
};
use dex_connector_atlassian_confluence::Client;
use dex_connectors_sdk::projectconfig::load_dex_web_project;
use serde_json::{Value, json};
use std::{
    collections::BTreeMap,
    error::Error,
    io::Write,
    net::TcpListener,
    sync::{
        Arc, Mutex,
        atomic::{AtomicUsize, Ordering},
    },
    thread::JoinHandle,
};

pub struct RecordedProvider {
    scenario: Value,
    expected_calls: usize,
    calls: Arc<AtomicUsize>,
    connection: tempfile::NamedTempFile,
    shutdown: Option<tokio::sync::oneshot::Sender<()>>,
    server: Option<JoinHandle<()>>,
}

impl RecordedProvider {
    #[allow(dead_code)]
    pub fn new(name: &str, failure_index: usize) -> Result<Self, Box<dyn Error>> {
        let scenario = Self::scenario(name)?;
        let successes = scenario["exchanges"].as_array().unwrap();
        let mut refused = successes[failure_index].clone();
        refused["status"] = json!(503);
        refused["body"] = json!("");
        let mut exchanges = successes[..failure_index].to_vec();
        exchanges.push(refused);
        exchanges.extend_from_slice(successes);
        exchanges.insert(0, Self::site_lookup());
        Self::from_exchanges(scenario, exchanges)
    }

    pub fn site_lookup() -> Value {
        let sites = json!([
            {"id": "11223344-a1b2-4b33-8c44-def123456789", "scopes": ["search:confluence"]},
            {"id": "11223344-a1b2-4b33-8c44-def123456780", "scopes": ["read:jira-work"]}
        ]);
        json!({
            "method": "GET", "path": "/oauth/token/accessible-resources",
            "requestHeaders": {"Accept": ["application/json"], "Authorization": ["Bearer confluence-access-token"]},
            "status": 200, "body": sites.to_string()
        })
    }

    pub fn scenario(name: &str) -> Result<Value, Box<dyn Error>> {
        let fixtures: Value = serde_json::from_str(include_str!(
            "../../../../../../conformance/connectors/atlassian/confluence/scenarios.json"
        ))?;
        Ok(fixtures["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|row| row["name"] == name)
            .ok_or("Confluence fixture missing")?
            .clone())
    }

    pub fn from_exchanges(scenario: Value, exchanges: Vec<Value>) -> Result<Self, Box<dyn Error>> {
        let expected_calls = exchanges.len();
        let listener = TcpListener::bind(("127.0.0.1", 0))?;
        listener.set_nonblocking(true)?;
        let endpoint = format!("http://{}", listener.local_addr()?);
        let mut connection = tempfile::NamedTempFile::new()?;
        connection.write_all(&serde_json::to_vec(&json!({
            "schemaVersion": "connectors.dex.dev/local-connections/v1alpha1",
            "connections": [{
                "connectorId": "confluence", "connectionName": "confluence",
                "modulePath": "github.com/superdurable/dex-connectors-library/connectors/atlassian/confluence/go",
                "provider": "atlassian", "configuration": {"endpoint": endpoint},
                "authMethodId": "oauth2", "credentialExpiresAt": "2090-01-01T00:00:00Z",
                "credentials": {"oauth_client_id": "fixture-application", "oauth_client_secret": "fixture-secret",
                                "access_token": "confluence-access-token", "refresh_token": "fixture-refresh"}
            }]
        }))?)?;
        let calls = Arc::new(AtomicUsize::new(0));
        let observed = calls.clone();
        let (shutdown, stop) = tokio::sync::oneshot::channel();
        let recorded_version_message = Arc::new(Mutex::new(None));
        let app = Router::new().fallback(
            move |method: Method, uri: Uri, headers: HeaderMap, body: Bytes| {
                let attempt = observed.fetch_add(1, Ordering::SeqCst);
                let exchange = exchanges.get(attempt).cloned();
                let recorded_version_message = Arc::clone(&recorded_version_message);
                async move {
                    let Some(mut exchange) = exchange else {
                        return (
                            StatusCode::BAD_REQUEST,
                            "extra Confluence request".to_owned(),
                        )
                            .into_response();
                    };
                    let expected_headers = exchange["requestHeaders"].as_object().unwrap();
                    let headers_match = expected_headers.iter().all(|(name, value)| {
                        headers.get(name).and_then(|value| value.to_str().ok()) == value[0].as_str()
                    });
                    let mut query = BTreeMap::<String, Vec<String>>::new();
                    for (key, value) in form_urlencoded::parse(uri.query().unwrap_or("").as_bytes())
                    {
                        query
                            .entry(key.into_owned())
                            .or_default()
                            .push(value.into_owned());
                    }
                    let expected_query =
                        exchange.get("query").cloned().unwrap_or_else(|| json!({}));
                    let mut version_message = recorded_version_message.lock().unwrap();
                    let body_matches = match exchange.get_mut("requestBody") {
                        Some(expected) => {
                            serde_json::from_slice::<Value>(&body).is_ok_and(|actual| {
                                matches_provider_body(expected, &actual, &mut version_message)
                            })
                        }
                        None => body.is_empty(),
                    };
                    if method.as_str() != exchange["method"].as_str().unwrap()
                        || Some(uri.path()) != exchange["path"].as_str()
                        || !headers_match
                        || !body_matches
                        || json!(query) != expected_query
                    {
                        return (
                            StatusCode::BAD_REQUEST,
                            "unexpected Confluence request".to_owned(),
                        )
                            .into_response();
                    }
                    let body = exchange["body"].as_str().unwrap();
                    let response = if exchange["returnVersionMessage"] == true {
                        let mut document: Value = serde_json::from_str(body).unwrap();
                        document["message"] = json!(
                            version_message
                                .as_deref()
                                .expect("recorded version message")
                        );
                        document.to_string()
                    } else {
                        body.to_owned()
                    };
                    (
                        StatusCode::from_u16(exchange["status"].as_u64().unwrap() as u16).unwrap(),
                        response,
                    )
                        .into_response()
                }
            },
        );
        let server = std::thread::spawn(move || {
            tokio::runtime::Builder::new_current_thread()
                .enable_all()
                .build()
                .unwrap()
                .block_on(async {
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
            expected_calls,
            calls,
            connection,
            shutdown: Some(shutdown),
            server: Some(server),
        })
    }

    pub fn client(&self) -> Result<Arc<Client>, Box<dyn Error>> {
        let project = load_dex_web_project(self.connection.path())?;
        Ok(Arc::new(Client::from_project(&project, "confluence")?))
    }

    pub fn input<Input: serde::de::DeserializeOwned>(&self) -> Input {
        serde_json::from_value(self.scenario["input"].clone()).unwrap()
    }

    pub fn verify<Output: serde::Serialize + serde::de::DeserializeOwned>(&self, output: Output) {
        self.assert_calls(self.expected_calls);
        let expected: Output =
            serde_json::from_value(self.scenario["expected"]["output"].clone()).unwrap();
        assert_eq!(
            serde_json::to_value(output).unwrap(),
            serde_json::to_value(expected).unwrap()
        );
    }
    pub fn assert_calls(&self, expected: usize) {
        assert_eq!(self.calls.load(Ordering::SeqCst), expected);
    }
}

fn matches_provider_body(
    expected: &mut Value,
    actual: &Value,
    recorded_message: &mut Option<String>,
) -> bool {
    if let Some(prefix) = expected["version"]["message"]
        .as_str()
        .and_then(|message| message.strip_suffix('*'))
    {
        let Some(message) = actual["version"]["message"].as_str() else {
            return false;
        };
        let is_valid = message
            .strip_prefix(prefix)
            .and_then(|suffix| suffix.strip_suffix(']'))
            .is_some_and(|marker| {
                marker.len() == 16
                    && marker
                        .bytes()
                        .all(|byte| byte.is_ascii_digit() || matches!(byte, b'a'..=b'f'))
            });
        if !is_valid
            || recorded_message
                .as_deref()
                .is_some_and(|recorded| message != recorded)
        {
            return false;
        }
        expected["version"]["message"] = json!(message);
        if *expected == *actual && recorded_message.is_none() {
            *recorded_message = Some(message.into());
        }
    }
    *expected == *actual
}

impl Drop for RecordedProvider {
    fn drop(&mut self) {
        if let Some(shutdown) = self.shutdown.take() {
            let _ = shutdown.send(());
        }
        if let Some(server) = self.server.take() {
            server.join().expect("Confluence fixture thread");
        }
    }
}
