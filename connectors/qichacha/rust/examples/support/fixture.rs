// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_qichacha::{Client, Credentials};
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
        let origin = format!("http://{}", listener.server_addr());
        let recorded: serde_json::Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json"))?;
        let name = format!("{operation}-fetched");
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
        let server = thread::spawn(move || {
            for attempt in 1..=2 {
                let req = listener
                    .recv_timeout(Duration::from_secs(40))
                    .unwrap()
                    .expect("provider request");
                assert_eq!(req.method(), &tiny_http::Method::Get);
                let (path, query) = req.url().split_once('?').unwrap();
                assert_eq!(path, "/ECIV4/GetBasicDetailsByName");
                let params: std::collections::HashMap<_, _> =
                    form_urlencoded::parse(query.as_bytes()).collect();
                assert_eq!(params.get("key").unwrap(), "REDACTED_QCC_APP_KEY");
                assert_eq!(params.get("keyword").unwrap(), "示例科技有限公司");
                let header = |name: &'static str| {
                    req.headers()
                        .iter()
                        .find(|h| h.field.equiv(name))
                        .unwrap()
                        .value
                        .as_str()
                };
                use md5::{Digest, Md5};
                assert_eq!(
                    header("Token"),
                    hex::encode_upper(Md5::digest(format!(
                        "REDACTED_QCC_APP_KEY{}REDACTED_QCC_SECRET",
                        header("Timespan")
                    )))
                );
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
            ConnectionRef::new("qichacha", "qichacha"),
            Credentials {
                app_key: SecretString::new("REDACTED_QCC_APP_KEY"),
                secret_key: SecretString::new("REDACTED_QCC_SECRET"),
            },
        )]));
        Ok(Arc::new(Client::with_http_client(
            &self.origin,
            1048576,
            Arc::new(credentials),
            ProviderHttpClient::new(Duration::from_secs(10), AddressPolicy::PrivateNetworkHttp)?,
            Arc::new(std::time::SystemTime::now),
        )?))
    }
    pub fn verify(self) {
        self.server.join().expect("Qichacha provider assertions");
    }
}
