// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_zoho_crm::{Client, Config, Credentials};
use dex_connectors_sdk::{
    ConnectionRef, SecretString, StaticCredentialProvider,
    providerhttp::{AddressPolicy, ProviderHttpClient},
};
use serde_json::{Value, json};
use std::{collections::BTreeMap, error::Error, sync::Arc, thread, time::Duration};
use tiny_http::{Response, Server, StatusCode};

pub struct RecordedProviderServer {
    pub input: Value,
    pub expected: Value,
    origin: String,
    server: thread::JoinHandle<()>,
}

impl RecordedProviderServer {
    pub fn start(operation: &str) -> Result<Self, Box<dyn Error>> {
        let listener = Server::http("127.0.0.1:0").map_err(|error| error.to_string())?;
        let origin = format!("http://{}/crm/v8", listener.server_addr());
        let recordings: Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json"))?;
        let name = format!("{operation}-success");
        let fixture = recordings["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|row| row["name"] == name)
            .expect("Zoho CRM success recording");
        let input = fixture["input"].clone();
        let expected = fixture["expected"]["output"].clone();
        let exchange = fixture["exchanges"][0].clone();
        let server = thread::spawn(move || {
            for attempt in 1..=2 {
                let mut request = listener
                    .recv_timeout(Duration::from_secs(40))
                    .unwrap()
                    .expect("provider request");
                assert_eq!(
                    request.method().as_str(),
                    exchange["method"].as_str().unwrap()
                );
                let (path, query) = request.url().split_once('?').unwrap_or((request.url(), ""));
                assert_eq!(
                    path,
                    format!("/crm/v8{}", exchange["path"].as_str().unwrap())
                );
                let mut received = BTreeMap::<String, Vec<String>>::new();
                for (key, value) in form_urlencoded::parse(query.as_bytes()) {
                    received
                        .entry(key.into_owned())
                        .or_default()
                        .push(value.into_owned());
                }
                assert_eq!(
                    json!(received),
                    exchange.get("query").cloned().unwrap_or(json!({}))
                );
                for (name, expected) in exchange["requestHeaders"].as_object().unwrap() {
                    let header = request
                        .headers()
                        .iter()
                        .find(|header| header.field.as_str().as_str().eq_ignore_ascii_case(name))
                        .expect("recorded request header");
                    assert_eq!(header.value.as_str(), expected[0].as_str().unwrap());
                }
                if let Some(expected) = exchange.get("requestBody") {
                    let body: Value = serde_json::from_reader(request.as_reader()).unwrap();
                    assert_eq!(&body, expected);
                }
                let status = if attempt == 1 { 503 } else { 200 };
                request
                    .respond(
                        Response::from_string(exchange["body"].as_str().unwrap())
                            .with_status_code(StatusCode(status)),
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
        let material = Credentials {
            auth_method: "zoho-us-oauth".into(),
            api_domain: "https://www.zohoapis.com".into(),
            access_token: SecretString::new("synthetic-access"),
            refresh_token: SecretString::new(""),
            client_id: String::new(),
            client_secret: SecretString::new(""),
        };
        let provider = StaticCredentialProvider::new(std::collections::HashMap::from([(
            ConnectionRef::new("zoho", "zoho-crm-sales"),
            material,
        )]));
        Ok(Arc::new(Client::with_http_clients(
            Config::default(),
            Arc::new(provider),
            ProviderHttpClient::new(Duration::from_secs(10), AddressPolicy::PrivateNetworkHttp)?,
            ProviderHttpClient::new(Duration::from_secs(8), AddressPolicy::PublicHttps)?,
            Some(&self.origin),
        )?))
    }

    pub fn verify(self) {
        self.server.join().expect("Zoho CRM provider assertions");
    }
}
