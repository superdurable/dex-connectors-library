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
        Arc,
        atomic::{AtomicUsize, Ordering},
    },
    time::{Duration, SystemTime},
};

const RECORDING_ORIGIN: &str = "http://127.0.0.1:12345";

pub struct RecordedProvider {
    pub input: Value,
    pub expected: Value,
    auth_method: &'static str,
    transport: Arc<RecordedExchanges>,
}

struct RecordedExchanges {
    successful: Vec<Value>,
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
        Ok(Self {
            input: row["input"].clone(),
            expected: row["expected"]["output"].clone(),
            auth_method: if name.ends_with("-repository-method")
                || matches!(
                    row["operation"].as_str(),
                    Some("setIssueState" | "replaceIssueLabels")
                ) {
                "github-oauth-repository"
            } else {
                "github-oauth"
            },
            transport: Arc::new(RecordedExchanges {
                successful: row["exchanges"].as_array().unwrap().clone(),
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
            self.transport.successful.len() + 1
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
        let exchange = &self.successful[order.saturating_sub(1)];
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
            assert_eq!(
                serde_json::from_slice::<Value>(&request.body).unwrap(),
                *body
            );
        } else {
            assert!(request.body.is_empty());
        }
        if order == 0 {
            return Ok(ProviderHttpResponse::new(
                503,
                ResponseHeaders::new(vec![]),
                Box::new(Cursor::new(Vec::<u8>::new())),
            ));
        }
        let headers = exchange["headers"]
            .as_object()
            .unwrap()
            .iter()
            .map(|(name, value)| (name.clone(), value.as_str().unwrap().into()))
            .collect();
        Ok(ProviderHttpResponse::new(
            exchange["status"].as_u64().unwrap() as u16,
            ResponseHeaders::new(headers),
            Box::new(Cursor::new(
                exchange["body"].as_str().unwrap().as_bytes().to_vec(),
            )),
        ))
    }
}
