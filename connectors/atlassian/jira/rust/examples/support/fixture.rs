// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use axum::{
    Router,
    body::Bytes,
    http::{HeaderMap, Method, StatusCode, Uri},
    response::IntoResponse,
};
use dex_connector_atlassian_jira::Client;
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

pub const CALL_PROPERTY_PLACEHOLDER: &str = "<runtime Jira Call ID hash>";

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
    pub fn new(name: &str) -> Result<Self, Box<dyn Error>> {
        let scenario = Self::scenario(name)?;
        let successful = scenario["exchanges"][0].clone();
        let mut unavailable = successful.clone();
        unavailable["status"] = json!(503);
        unavailable["body"] = json!("");
        let exchanges = vec![
            Self::site_lookup(),
            unavailable,
            Self::site_lookup(),
            successful,
        ];
        Self::from_exchanges(scenario, exchanges)
    }

    pub fn site_lookup() -> Value {
        let sites = json!([
            {"id": "11223344-a1b2-4b33-8c44-def123456789", "scopes": ["read:jira-work"]},
            {"id": "11223344-a1b2-4b33-8c44-def123456780", "scopes": ["search:confluence"]}
        ]);
        json!({
            "method": "GET", "path": "/oauth/token/accessible-resources",
            "requestHeaders": {"Accept": ["application/json"], "Authorization": ["Bearer jira-access-token"]},
            "status": 200, "body": sites.to_string()
        })
    }

    pub fn scenario(name: &str) -> Result<Value, Box<dyn Error>> {
        let fixtures: Value = serde_json::from_str(include_str!(
            "../../../../../../conformance/connectors/atlassian/jira/scenarios.json"
        ))?;
        Ok(fixtures["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|row| row["name"] == name)
            .ok_or("Jira fixture missing")?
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
                "connectorId": "jira", "connectionName": "jira",
                "modulePath": "github.com/superdurable/dex-connectors-library/connectors/atlassian/jira/go",
                "provider": "atlassian", "configuration": {"endpoint": endpoint},
                "authMethodId": "oauth2", "credentialExpiresAt": "2090-01-01T00:00:00Z",
                "credentials": {"oauth_client_id": "fixture-application", "oauth_client_secret": "fixture-secret",
                                "access_token": "jira-access-token", "refresh_token": "fixture-refresh"}
            }]
        }))?)?;
        let calls = Arc::new(AtomicUsize::new(0));
        let observed = calls.clone();
        let (shutdown, stop) = tokio::sync::oneshot::channel();
        let call_property = Arc::new(Mutex::new(None::<String>));
        let app = Router::new().fallback(
            move |method: Method, uri: Uri, headers: HeaderMap, body: Bytes| {
                let attempt = observed.fetch_add(1, Ordering::SeqCst);
                let exchange = exchanges.get(attempt).cloned();
                let call_property = call_property.clone();
                async move {
                    let Some(exchange) = exchange else {
                        return (StatusCode::BAD_REQUEST, "extra Jira request".to_owned())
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
                    let mut observed_property = call_property.lock().unwrap();
                    let body_matches = match exchange.get("requestBody") {
                        Some(expected) => matches_body(expected, &body, &mut observed_property),
                        None => body.is_empty(),
                    };
                    let path = exchange["path"].as_str().unwrap();
                    let expected_path = if path.starts_with("/oauth/") {
                        path.to_owned()
                    } else {
                        format!("/ex/jira/11223344-a1b2-4b33-8c44-def123456789/rest/api/3{path}")
                    };
                    if method.as_str() != exchange["method"].as_str().unwrap()
                        || uri.path() != expected_path
                        || !headers_match
                        || headers.contains_key("idempotency-key")
                        || !body_matches
                        || json!(query) != expected_query
                    {
                        return (
                            StatusCode::BAD_REQUEST,
                            "unexpected Jira request".to_owned(),
                        )
                            .into_response();
                    }
                    let mut response = exchange["body"].as_str().unwrap().to_owned();
                    if response.contains(CALL_PROPERTY_PLACEHOLDER) {
                        response = response.replace(
                            CALL_PROPERTY_PLACEHOLDER,
                            observed_property
                                .as_deref()
                                .expect("missing sent Jira Call ID hash"),
                        );
                    }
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
        Ok(Arc::new(Client::from_project(&project, "jira")?))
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

fn matches_body(expected: &Value, body: &[u8], call_property: &mut Option<String>) -> bool {
    let Ok(mut actual) = serde_json::from_slice::<Value>(body) else {
        return false;
    };
    if expected["properties"][0]["value"] == CALL_PROPERTY_PLACEHOLDER {
        let Some(property) = actual.pointer_mut("/properties/0/value") else {
            return false;
        };
        let Some(value) = property.as_str() else {
            return false;
        };
        if value.len() != 64 || !value.bytes().all(|byte| byte.is_ascii_hexdigit()) {
            return false;
        }
        if call_property.get_or_insert_with(|| value.to_owned()) != value {
            return false;
        }
        *property = CALL_PROPERTY_PLACEHOLDER.into();
    }
    actual == *expected
}

impl Drop for RecordedProvider {
    fn drop(&mut self) {
        if let Some(shutdown) = self.shutdown.take() {
            let _ = shutdown.send(());
        }
        if let Some(server) = self.server.take() {
            server.join().expect("Jira fixture thread");
        }
    }
}
