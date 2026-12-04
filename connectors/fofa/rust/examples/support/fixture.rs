// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_fofa::Client;
use dex_connectors_sdk::providerhttp::{
    AddressPolicy, ProviderHttpClient, ProviderHttpError, ProviderHttpRequest,
    ProviderHttpResponse, ProviderHttpTransport,
};
use dex_connectors_sdk::{ConnectionRef, SecretString, StaticCredentialProvider};
use std::collections::HashMap;
use std::{error::Error, sync::Arc, thread, time::Duration};
use tiny_http::{Response, Server, StatusCode};

pub struct RecordedProviderServer {
    pub input: serde_json::Value,
    pub expected: serde_json::Value,
    origin: String,
    server: thread::JoinHandle<()>,
}
impl RecordedProviderServer {
    pub fn start(operation: &'static str) -> Result<Self, Box<dyn Error>> {
        let listener = Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
        let origin = format!("http://{}", listener.server_addr());
        let recorded: serde_json::Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json"))?;
        let name = format!("{operation}-found");
        let scenario = recorded["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|s| s["name"] == name)
            .unwrap();
        let input = scenario["input"].clone();
        let exchange = &scenario["exchanges"][0];
        let mut path = exchange["path"].as_str().unwrap().to_owned();
        if let Some(query) = exchange["query"].as_object() {
            let mut params = form_urlencoded::Serializer::new(String::new());
            for (key, values) in query {
                for value in values.as_array().unwrap() {
                    params.append_pair(key, value.as_str().unwrap());
                }
            }
            let encoded = params.finish().replace('*', "%2A").replace("%7E", "~");
            if !encoded.is_empty() {
                path.push('?');
                path.push_str(&encoded);
            }
        }
        let expected = scenario["expected"]["output"].clone();
        let body = scenario["exchanges"][0]["body"]
            .as_str()
            .unwrap()
            .to_owned();
        let server = thread::spawn(move || {
            for attempt in 1..=2 {
                let req = listener
                    .recv_timeout(Duration::from_secs(40))
                    .unwrap()
                    .expect("provider request");
                assert_eq!(req.method(), &tiny_http::Method::Get);
                assert_eq!(req.url(), path);
                assert!(!req.headers().iter().any(|h| h.field.equiv("Authorization")));
                let status = if attempt == 1 { 503 } else { 200 };
                req.respond(
                    Response::from_string(body.clone()).with_status_code(StatusCode(status)),
                )
                .unwrap();
            }
        });
        Ok(Self {
            origin,
            server,
            expected,
            input,
        })
    }
    pub fn client(&self) -> Result<Arc<Client>, Box<dyn Error>> {
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            ConnectionRef::new("fofa", "fofa"),
            SecretString::new("test-secret"),
        )]));
        let transport = LoopbackTransport {
            origin: self.origin.clone(),
            client: ProviderHttpClient::new(Duration::from_secs(15), AddressPolicy::LoopbackOnly)?,
        };
        let http =
            ProviderHttpClient::with_transport(Arc::new(transport), Duration::from_secs(15))?;
        Ok(Arc::new(Client::with_http_client(
            0,
            Arc::new(credentials),
            http,
        )?))
    }
    pub fn verify(self) {
        self.server.join().expect("FOFA provider assertions");
    }
}

struct LoopbackTransport {
    origin: String,
    client: ProviderHttpClient,
}

impl ProviderHttpTransport for LoopbackTransport {
    fn send(
        &self,
        request: &ProviderHttpRequest,
        timeout: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        let path = request
            .url
            .strip_prefix("https://fofa.info")
            .expect("fixed FOFA origin");
        let request = ProviderHttpRequest {
            method: request.method.clone(),
            url: format!("{}{path}", self.origin),
            headers: request.headers.clone(),
            body: request.body.clone(),
        };
        self.client.send_traced_within(&request, timeout)
    }
}
