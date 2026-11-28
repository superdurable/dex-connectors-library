// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_meta_instagram_business::Client;
use dex_connectors_sdk::{
    ConnectionRef, SecretString, StaticCredentialProvider,
    providerhttp::{AddressPolicy, ProviderHttpClient},
};
use std::{error::Error, sync::Arc, thread, time::Duration};
use tiny_http::{Response, Server, StatusCode};

pub struct RecordedProviderServer {
    pub expected: serde_json::Value,
    origin: String,
    server: thread::JoinHandle<()>,
}
impl RecordedProviderServer {
    pub fn start(operation: &'static str) -> Result<Self, Box<dyn Error>> {
        let listener = Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
        let origin = format!("http://{}/v25.0", listener.server_addr());
        let recorded: serde_json::Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json"))?;
        let name = format!("{operation}-success");
        let scenario = recorded["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|s| s["name"] == name)
            .unwrap();
        let expected = scenario["expected"]["output"].clone();
        let body = scenario["exchanges"][0]["body"]
            .as_str()
            .unwrap()
            .to_owned();
        let path = format!(
            "/v25.0{}",
            scenario["exchanges"][0]["path"].as_str().unwrap()
        );
        let query = scenario["exchanges"][0]["query"].clone();
        let server = thread::spawn(move || {
            for attempt in 1..=2 {
                let req = listener
                    .recv_timeout(Duration::from_secs(40))
                    .unwrap()
                    .expect("provider request");
                assert_eq!(req.method(), &tiny_http::Method::Get);
                let (resource, parameters) = req.url().split_once('?').unwrap();
                assert_eq!(resource, path);
                let mut actual = std::collections::BTreeMap::<String, Vec<String>>::new();
                for (key, value) in form_urlencoded::parse(parameters.as_bytes()) {
                    actual
                        .entry(key.into_owned())
                        .or_default()
                        .push(value.into_owned());
                }
                assert_eq!(serde_json::json!(actual), query);
                assert!(req.headers().iter().any(|h| h.field.equiv("Authorization")
                    && h.value.as_str() == "Bearer test-instagram-token"));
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
        })
    }
    pub fn client(&self) -> Result<Arc<Client>, Box<dyn Error>> {
        let credentials = StaticCredentialProvider::new(std::collections::HashMap::from([(
            ConnectionRef::new("instagram-business", "instagram-business"),
            SecretString::new("test-instagram-token"),
        )]));
        Ok(Arc::new(Client::with_http_client(
            &self.origin,
            1048576,
            Arc::new(credentials),
            ProviderHttpClient::new(Duration::from_secs(15), AddressPolicy::PrivateNetworkHttp)?,
        )?))
    }
    pub fn verify(self) {
        self.server
            .join()
            .expect("InstagramBusiness provider assertions");
    }
}
