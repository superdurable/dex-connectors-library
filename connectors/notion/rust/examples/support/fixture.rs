// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_notion::{Client, Config, Credentials};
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

pub struct RecordedProvider {
    pub input: Value,
    pub expected: Value,
    transport: Arc<RecordedExchanges>,
}

struct RecordedExchanges {
    exchanges: Vec<Value>,
    retry_exchange: usize,
    attempts: AtomicUsize,
}

impl RecordedProvider {
    pub fn new(name: &str, retry_exchange: usize) -> Result<Self, Box<dyn Error>> {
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
            transport: Arc::new(RecordedExchanges {
                exchanges: row["exchanges"].as_array().unwrap().clone(),
                retry_exchange,
                attempts: AtomicUsize::new(0),
            }),
        })
    }

    pub fn client(&self, connection_name: &str) -> Result<Arc<Client>, Box<dyn Error>> {
        let key = ConnectionRef::new("notion", connection_name);
        let credentials = Credentials {
            api_token: SecretString::new("ntn_test_token_value"),
        };
        let http =
            ProviderHttpClient::with_transport(self.transport.clone(), Duration::from_secs(15))?;
        Ok(Arc::new(Client::with_http_client(
            Config::default(),
            Arc::new(StaticCredentialProvider::new(HashMap::from([(
                key,
                credentials,
            )]))),
            http,
            SystemTime::now,
        )?))
    }

    pub fn verify(self) {
        assert_eq!(
            self.transport.attempts.load(Ordering::SeqCst),
            self.transport.exchanges.len() + 1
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
        let recorded_index = order - usize::from(order > self.retry_exchange);
        let exchange = &self.exchanges[recorded_index];
        assert_eq!(request.method, exchange["method"]);
        let (endpoint, encoded_query) = request.url.split_once('?').unwrap_or((&request.url, ""));
        assert_eq!(
            endpoint,
            format!(
                "https://api.notion.com/v1{}",
                exchange["path"].as_str().unwrap()
            )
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
        if order == self.retry_exchange {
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
