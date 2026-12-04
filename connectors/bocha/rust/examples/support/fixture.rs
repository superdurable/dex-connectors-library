// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_bocha::Client;
use dex_connectors_sdk::{
    ConnectionRef, SecretString, StaticCredentialProvider,
    providerhttp::{AddressPolicy, ProviderHttpClient},
};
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
        let expected = scenario["expected"]["output"].clone();
        let body = scenario["exchanges"][0]["body"]
            .as_str()
            .unwrap()
            .to_owned();
        let request_body = scenario["exchanges"][0]["requestBody"].clone();
        let server = thread::spawn(move || {
            for attempt in 1..=2 {
                let mut req = listener
                    .recv_timeout(Duration::from_secs(40))
                    .unwrap()
                    .expect("provider request");
                assert_eq!(req.method(), &tiny_http::Method::Post);
                assert_eq!(req.url(), "/v1/web-search");
                assert!(req.headers().iter().any(|h| h.field.equiv("Authorization")
                    && h.value.as_str() == "Bearer test-bocha-key"));
                assert!(
                    req.headers()
                        .iter()
                        .any(|h| h.field.equiv("Accept") && h.value.as_str() == "application/json")
                );
                assert!(req.headers().iter().any(
                    |h| h.field.equiv("Content-Type") && h.value.as_str() == "application/json"
                ));
                let actual: serde_json::Value = serde_json::from_reader(req.as_reader()).unwrap();
                assert_eq!(request_body, actual);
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
        let credentials = StaticCredentialProvider::new(std::collections::HashMap::from([(
            ConnectionRef::new("bocha", "bocha"),
            SecretString::new("test-bocha-key"),
        )]));
        Ok(Arc::new(Client::with_http_client(
            "https://api.bochaai.com",
            2097152,
            Arc::new(credentials),
            ProviderHttpClient::with_transport(
                Arc::new(LoopbackProvider {
                    origin: self.origin.clone(),
                    http: ProviderHttpClient::new(
                        Duration::from_secs(10),
                        AddressPolicy::PrivateNetworkHttp,
                    )?,
                }),
                Duration::from_secs(10),
            )?,
        )?))
    }
    pub fn verify(self) {
        self.server.join().expect("Bocha provider assertions");
    }
}

struct LoopbackProvider {
    origin: String,
    http: ProviderHttpClient,
}
impl dex_connectors_sdk::providerhttp::ProviderHttpTransport for LoopbackProvider {
    fn send(
        &self,
        request: &dex_connectors_sdk::providerhttp::ProviderHttpRequest,
        timeout: Duration,
    ) -> Result<
        dex_connectors_sdk::providerhttp::ProviderHttpResponse,
        dex_connectors_sdk::providerhttp::ProviderHttpError,
    > {
        assert_eq!(request.url, "https://api.bochaai.com/v1/web-search");
        let mut local = request.clone();
        local.url = format!("{}/v1/web-search", self.origin);
        self.http.send_traced_within(&local, timeout)
    }
}
