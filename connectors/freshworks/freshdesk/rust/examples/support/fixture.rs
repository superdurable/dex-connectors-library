// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use axum::{
    Router,
    body::Bytes,
    http::{HeaderMap, Method, StatusCode, Uri},
    response::IntoResponse,
};
use dex_connector_freshworks_freshdesk::Client;
use dex_connectors_sdk::providerhttp::{AddressPolicy, ProviderHttpClient};
use dex_connectors_sdk::{ConnectionRef, SecretString, StaticCredentialProvider};
use serde_json::{Value, json};
use std::{
    collections::{BTreeMap, HashMap},
    error::Error,
    net::TcpListener,
    sync::{
        Arc,
        atomic::{AtomicUsize, Ordering},
    },
    thread::JoinHandle,
    time::Duration,
};

pub struct RecordedProvider {
    scenario: Value,
    expected_calls: usize,
    calls: Arc<AtomicUsize>,
    endpoint: String,
    shutdown: Option<tokio::sync::oneshot::Sender<()>>,
    server: Option<JoinHandle<()>>,
}

impl RecordedProvider {
    pub fn new(name: &str) -> Result<Self, Box<dyn Error>> {
        let scenario = Self::scenario(name)?;
        let successes = scenario["exchanges"].as_array().unwrap();
        let mut refused = successes[0].clone();
        refused["status"] = json!(503);
        refused["body"] = json!("");
        let mut exchanges = vec![refused];
        exchanges.extend_from_slice(successes);
        Self::from_exchanges(scenario, exchanges)
    }

    pub fn scenario(name: &str) -> Result<Value, Box<dyn Error>> {
        let fixtures: Value = serde_json::from_str(include_str!(
            "../../../../../../conformance/connectors/freshworks/freshdesk/scenarios.json"
        ))?;
        Ok(fixtures["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|row| row["name"] == name)
            .ok_or("Freshdesk fixture missing")?
            .clone())
    }

    pub fn from_exchanges(scenario: Value, exchanges: Vec<Value>) -> Result<Self, Box<dyn Error>> {
        let expected_calls = exchanges.len();
        let listener = TcpListener::bind(("127.0.0.1", 0))?;
        listener.set_nonblocking(true)?;
        let endpoint = format!("http://{}/api/v2", listener.local_addr()?);
        let calls = Arc::new(AtomicUsize::new(0));
        let observed = calls.clone();
        let (shutdown, stop) = tokio::sync::oneshot::channel();
        let app = Router::new().fallback(
            move |method: Method, uri: Uri, headers: HeaderMap, body: Bytes| {
                let attempt = observed.fetch_add(1, Ordering::SeqCst);
                let exchange = exchanges.get(attempt).cloned();
                async move {
                    let Some(exchange) = exchange else {
                        return (
                            StatusCode::BAD_REQUEST,
                            "extra Freshdesk request".to_owned(),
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
                    let body_matches = match exchange.get("requestBody") {
                        Some(expected) => {
                            serde_json::from_slice::<Value>(&body).as_ref().ok() == Some(expected)
                        }
                        None => body.is_empty(),
                    };
                    if method.as_str() != exchange["method"].as_str().unwrap()
                        || uri.path().strip_prefix("/api/v2") != exchange["path"].as_str()
                        || !headers_match
                        || !body_matches
                        || json!(query) != expected_query
                    {
                        return (
                            StatusCode::BAD_REQUEST,
                            "unexpected Freshdesk request".to_owned(),
                        )
                            .into_response();
                    }
                    (
                        StatusCode::from_u16(exchange["status"].as_u64().unwrap() as u16).unwrap(),
                        exchange["body"].as_str().unwrap().to_owned(),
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
            endpoint,
            shutdown: Some(shutdown),
            server: Some(server),
        })
    }

    pub fn client(&self) -> Result<Arc<Client>, Box<dyn Error>> {
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            ConnectionRef::new("freshdesk", "freshdesk"),
            SecretString::new("freshdeskTestKey0123456789"),
        )]));
        let http =
            ProviderHttpClient::new(Duration::from_secs(12), AddressPolicy::PrivateNetworkHttp)?;
        Ok(Arc::new(Client::with_http_client(
            &self.endpoint,
            0,
            Arc::new(credentials),
            http,
        )?))
    }

    pub fn input<Input: serde::de::DeserializeOwned>(&self) -> Input {
        serde_json::from_value(self.scenario["input"].clone()).unwrap()
    }

    pub fn verify(&self, output: impl serde::Serialize) {
        self.assert_calls(self.expected_calls);
        assert_eq!(
            serde_json::to_value(output).unwrap(),
            self.scenario["expected"]["output"]
        );
    }
    pub fn assert_calls(&self, expected: usize) {
        assert_eq!(self.calls.load(Ordering::SeqCst), expected);
    }
}

impl Drop for RecordedProvider {
    fn drop(&mut self) {
        if let Some(shutdown) = self.shutdown.take() {
            let _ = shutdown.send(());
        }
        if let Some(server) = self.server.take() {
            server.join().expect("Freshdesk fixture thread");
        }
    }
}
