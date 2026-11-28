// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_jushuitan::Client;
use std::{error::Error, io::Write, sync::Arc, thread, time::Duration};
use tiny_http::{Response, Server, StatusCode};

pub struct RecordedProviderServer {
    pub expected: serde_json::Value,
    settings: tempfile::NamedTempFile,
    origin: String,
    server: thread::JoinHandle<()>,
}
impl RecordedProviderServer {
    pub fn start(operation: &'static str) -> Result<Self, Box<dyn Error>> {
        let listener = Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
        let origin = format!("http://{}", listener.server_addr());
        let mut settings = tempfile::NamedTempFile::new()?;
        let config = serde_json::json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"jushuitan","connectionName":"jushuitan","provider":"jushuitan",
            "modulePath":"github.com/superdurable/dex-connectors-library/connectors/jushuitan/go",
            "configuration":{"timeout":0,"maxResponseBytes":0},
            "credentials":{"app_key": "key-123", "app_secret": "secret-123", "access_token": "token-123"}
        }]});
        settings.write_all(&serde_json::to_vec(&config)?)?;
        let recorded: serde_json::Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json"))?;
        let name = format!("{operation}-found");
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
        let path = format!("{}", scenario["exchanges"][0]["path"].as_str().unwrap());
        let exchange = &scenario["exchanges"][0];
        let form = exchange["form"].clone();
        let server = thread::spawn(move || {
            for attempt in 1..=2 {
                let mut req = listener
                    .recv_timeout(Duration::from_secs(40))
                    .unwrap()
                    .expect("provider request");
                assert_eq!(req.method(), &tiny_http::Method::Post);
                assert_eq!(req.url(), path);
                assert!(req.headers().iter().any(|h| h.field.equiv("Content-Type")
                    && h.value.as_str() == "application/x-www-form-urlencoded;charset=UTF-8"));
                let mut bytes = Vec::new();
                req.as_reader().read_to_end(&mut bytes).unwrap();
                let mut actual = std::collections::BTreeMap::<String, Vec<String>>::new();
                for (key, value) in form_urlencoded::parse(&bytes) {
                    actual
                        .entry(key.into_owned())
                        .or_default()
                        .push(value.into_owned());
                }
                use md5::{Digest, Md5};
                let time = actual["timestamp"][0].parse::<u64>().unwrap();
                assert!(
                    std::time::SystemTime::now()
                        .duration_since(std::time::UNIX_EPOCH)
                        .unwrap()
                        .as_secs()
                        .abs_diff(time)
                        < 60
                );
                let mut signed = String::from("secret-123");
                for (key, values) in &actual {
                    if key != "sign" {
                        signed.push_str(key);
                        signed.push_str(&values[0]);
                    }
                }
                assert_eq!(
                    actual["sign"][0],
                    hex::encode(Md5::digest(signed.as_bytes()))
                );
                for key in ["timestamp", "sign"] {
                    actual.insert(key.into(), vec![form[key][0].as_str().unwrap().into()]);
                }
                assert_eq!(serde_json::json!(actual), form);
                let status = if attempt == 1 { 503 } else { 200 };
                let response =
                    Response::from_string(body.clone()).with_status_code(StatusCode(status));
                req.respond(response).unwrap();
            }
        });
        Ok(Self {
            settings,
            origin,
            server,
            expected,
        })
    }
    pub fn client(&self) -> Result<Arc<Client>, Box<dyn Error>> {
        let project =
            dex_connectors_sdk::projectconfig::load_dex_web_project(self.settings.path())?;
        Ok(Arc::new(Client::from_project_with_transport(
            &project,
            "jushuitan",
            Arc::new(ForwardToFixture(self.origin.clone())),
        )?))
    }
    pub fn verify(self) {
        self.server.join().expect("Jushuitan provider assertions");
    }
}

use dex_connectors_sdk::providerhttp::{
    AddressPolicy, ProviderHttpClient, ProviderHttpError, ProviderHttpRequest,
    ProviderHttpResponse, ProviderHttpTransport,
};
struct ForwardToFixture(String);
impl ProviderHttpTransport for ForwardToFixture {
    fn send(
        &self,
        request: &ProviderHttpRequest,
        timeout: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        assert_eq!(
            request.url,
            "https://openapi.jushuitan.com/open/shops/query"
        );
        let mut forwarded = request.clone();
        forwarded.url = format!("{}/open/shops/query", self.0);
        ProviderHttpClient::new(timeout, AddressPolicy::PrivateNetworkHttp)
            .unwrap()
            .send_traced(&forwarded)
    }
}
