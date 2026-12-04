// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_microsoft_todo::{Client, Config, Credentials};
use dex_connectors_sdk::{
    ConnectionRef, SecretString, StaticCredentialProvider,
    providerhttp::{
        ProviderHttpClient, ProviderHttpError, ProviderHttpRequest, ProviderHttpResponse,
        ProviderHttpTransport, ResponseHeaders,
    },
};
use serde_json::{Value, json};
use std::{
    io::Cursor,
    sync::{
        Arc,
        atomic::{AtomicUsize, Ordering},
    },
    time::Duration,
};

pub struct RecordedProvider {
    pub input: Value,
    pub expected: Value,
    transport: Arc<RecordedExchange>,
}

struct RecordedExchange {
    request: Value,
    attempts: AtomicUsize,
}

impl RecordedProvider {
    pub fn new(name: &str) -> Result<Self, Box<dyn std::error::Error>> {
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
            transport: Arc::new(RecordedExchange {
                request: row["exchanges"][0].clone(),
                attempts: AtomicUsize::new(0),
            }),
        })
    }

    pub fn client(&self) -> Result<Arc<Client>, Box<dyn std::error::Error>> {
        let key = ConnectionRef::new("microsoft", "microsoft-todo");
        let credentials = Credentials {
            access_token: SecretString::new("sample-access-token"),
            oauth_client_id: "sample-client-id".into(),
            oauth_client_secret: SecretString::new("sample-client-secret"),
            refresh_token: SecretString::new("sample-refresh-token"),
        };
        let transport =
            ProviderHttpClient::with_transport(self.transport.clone(), Duration::from_secs(15))?;
        Ok(Arc::new(Client::with_http_clients(
            Config::default(),
            Arc::new(StaticCredentialProvider::new(
                std::collections::HashMap::from([(key, credentials)]),
            )),
            transport.clone(),
            transport,
        )?))
    }

    pub fn verify(self) {
        assert_eq!(self.transport.attempts.load(Ordering::SeqCst), 2);
    }
}

impl ProviderHttpTransport for RecordedExchange {
    fn send(
        &self,
        request: &ProviderHttpRequest,
        _: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        let order = self.attempts.fetch_add(1, Ordering::SeqCst);
        assert!(order < 2);
        assert_eq!(request.method, self.request["method"]);
        assert_eq!(
            request.url,
            format!(
                "https://graph.microsoft.com/v1.0{}",
                self.request["path"].as_str().unwrap()
            )
        );
        assert_eq!(
            request.headers.len(),
            self.request["requestHeaders"].as_object().unwrap().len()
        );
        for (key, value) in &request.headers {
            assert_eq!(json!([value]), self.request["requestHeaders"][key]);
        }
        assert!(request.body.is_empty());
        let status = if order == 0 {
            503
        } else {
            self.request["status"].as_u64().unwrap() as u16
        };
        Ok(ProviderHttpResponse::new(
            status,
            ResponseHeaders::new(vec![]),
            Box::new(Cursor::new(
                self.request["body"].as_str().unwrap().as_bytes().to_vec(),
            )),
        ))
    }
}
