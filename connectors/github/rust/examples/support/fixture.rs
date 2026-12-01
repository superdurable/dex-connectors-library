// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_github::{Client, Config, Credentials};
use dex_connectors_sdk::{
    ConnectionRef, SecretString, StaticCredentialProvider,
    providerhttp::{
        ProviderHttpClient, ProviderHttpError, ProviderHttpRequest, ProviderHttpResponse,
        ProviderHttpTransport, ResponseHeaders,
    },
};
use serde_json::{Value, json};
use std::{
    collections::{BTreeMap, HashMap},
    error::Error,
    io::Cursor,
    sync::{
        Arc, Mutex,
        atomic::{AtomicUsize, Ordering},
    },
    time::{Duration, SystemTime},
};

const RECORDING_ORIGIN: &str = "http://127.0.0.1:12345";
const MARKER_PREFIX: &str = "<!-- dex-connector-call: ";

pub struct RecordedProvider {
    pub input: Value,
    pub expected: Value,
    auth_method: &'static str,
    transport: Arc<RecordedExchanges>,
}

struct RecordedExchanges {
    exchanges: Vec<Value>,
    marker: Mutex<Option<(String, String)>>,
    attempts: AtomicUsize,
}

impl RecordedProvider {
    pub fn new(name: &str) -> Result<Self, Box<dyn Error>> {
        let recordings: Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json"))?;
        let row = recordings["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|row| row["name"] == name)
            .expect("recorded success scenario");
        let mut exchanges = row["exchanges"].as_array().unwrap().clone();
        let index = usize::from(name.ends_with("-502-read-back-found"));
        let mut outage = exchanges[index].clone();
        outage["status"] = json!(if index == 1 { 502 } else { 503 });
        outage["headers"] = json!({});
        outage["body"] = json!("");
        exchanges.insert(index, outage);
        Ok(Self {
            input: row["input"].clone(),
            expected: row["expected"]["output"].clone(),
            auth_method: if name.ends_with("-repository-method")
                || matches!(
                    row["operation"].as_str(),
                    Some(
                        "setIssueState"
                            | "replaceIssueLabels"
                            | "createIssue"
                            | "createIssueComment"
                    )
                ) {
                "github-oauth-repository"
            } else {
                "github-oauth"
            },
            transport: Arc::new(RecordedExchanges {
                exchanges,
                marker: Mutex::new(None),
                attempts: AtomicUsize::new(0),
            }),
        })
    }

    pub fn client(&self, connection_name: &str) -> Result<Arc<Client>, Box<dyn Error>> {
        let key = ConnectionRef::new("github", connection_name);
        let credentials = Credentials {
            auth_method: self.auth_method.into(),
            access_token: SecretString::new("manifest-access-token"),
            oauth_client_id: "manifest-client-id".into(),
            oauth_client_secret: SecretString::new("manifest-client-secret"),
            refresh_token: SecretString::new(""),
        };
        let http =
            ProviderHttpClient::with_transport(self.transport.clone(), Duration::from_secs(15))?;
        Ok(Arc::new(Client::with_http_clients(
            Config {
                base_url: RECORDING_ORIGIN.into(),
                ..Config::default()
            },
            Arc::new(StaticCredentialProvider::new(HashMap::from([(
                key,
                credentials,
            )]))),
            http.clone(),
            http,
            SystemTime::now,
        )?))
    }

    pub fn verify(self) {
        assert_eq!(
            self.transport.attempts.load(Ordering::SeqCst),
            self.transport.exchanges.len()
        );
    }
}

impl ProviderHttpTransport for RecordedExchanges {
    fn send(
        &self,
        request: &ProviderHttpRequest,
        _: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        let order = self.attempts.fetch_add(1, Ordering::SeqCst);
        let exchange = &self.exchanges[order];
        assert_eq!(request.method, exchange["method"]);
        let (endpoint, encoded_query) = request.url.split_once('?').unwrap_or((&request.url, ""));
        assert_eq!(
            endpoint,
            format!("{RECORDING_ORIGIN}{}", exchange["path"].as_str().unwrap())
        );
        let mut query: BTreeMap<String, Vec<String>> = BTreeMap::new();
        for (name, value) in form_urlencoded::parse(encoded_query.as_bytes()) {
            query
                .entry(name.into_owned())
                .or_default()
                .push(value.into_owned());
        }
        assert_eq!(
            json!(query),
            exchange.get("query").cloned().unwrap_or(json!({}))
        );
        assert_eq!(
            request.headers.len(),
            exchange["requestHeaders"].as_object().unwrap().len()
        );
        for (name, value) in &request.headers {
            assert_eq!(json!([value]), exchange["requestHeaders"][name]);
        }
        if let Some(body) = exchange.get("requestBody") {
            let actual: Value = serde_json::from_slice(&request.body).unwrap();
            self.check_body(body, &actual);
        } else {
            assert!(request.body.is_empty());
        }
        let headers = exchange["headers"]
            .as_object()
            .unwrap()
            .iter()
            .map(|(name, value)| (name.clone(), value.as_str().unwrap().into()))
            .collect();
        let body = exchange["body"].as_str().unwrap();
        let replacement = self.marker.lock().unwrap();
        let body = replacement.as_ref().map_or_else(
            || body.to_owned(),
            |(recorded, actual)| body.replace(recorded, actual),
        );
        Ok(ProviderHttpResponse::new(
            exchange["status"].as_u64().unwrap() as u16,
            ResponseHeaders::new(headers),
            Box::new(Cursor::new(body.into_bytes())),
        ))
    }
}

impl RecordedExchanges {
    fn check_body(&self, expected: &Value, actual: &Value) {
        let mut expected = expected.clone();
        if let Some((prefix, recorded)) = expected["body"]
            .as_str()
            .and_then(|body| body.rsplit_once(MARKER_PREFIX))
        {
            let (_, marker) = actual["body"]
                .as_str()
                .unwrap()
                .rsplit_once(MARKER_PREFIX)
                .unwrap();
            let digest = marker.strip_suffix(" -->").unwrap();
            assert_eq!(digest.len(), 64);
            assert!(
                digest
                    .bytes()
                    .all(|byte| byte.is_ascii_digit() || (b'a'..=b'f').contains(&byte))
            );
            let substitution = (recorded.to_owned(), marker.to_owned());
            let rewritten = format!("{prefix}{MARKER_PREFIX}{marker}");
            let mut remembered = self.marker.lock().unwrap();
            if let Some(previous) = remembered.as_ref() {
                assert_eq!(previous, &substitution);
            } else {
                *remembered = Some(substitution);
            }
            expected["body"] = json!(rewritten);
        }
        assert_eq!(actual, &expected);
    }
}
