// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_microsoft_outlook_mail::{Client, Config, Credentials};
use dex_connectors_sdk::{
    ConnectionRef, SecretString, StaticCredentialProvider,
    providerhttp::{AddressPolicy, ProviderHttpClient},
};
use serde_json::{Value, json};
use std::{
    collections::BTreeMap,
    error::Error,
    sync::{Arc, Mutex},
    thread,
    time::Duration,
};
use tiny_http::{Response, Server, StatusCode};

const MAILBOX: &str = "support@example.invalid";

pub struct RecordedProviderServer {
    pub input: Value,
    expected: Value,
    marker: Arc<Mutex<Option<String>>>,
    origin: String,
    is_app_only: bool,
    server: thread::JoinHandle<()>,
}

impl RecordedProviderServer {
    pub fn start(
        name: &str,
        is_app_only: bool,
        recovery: Option<&str>,
    ) -> Result<Self, Box<dyn Error>> {
        let listener = Server::http("127.0.0.1:0").map_err(|error| error.to_string())?;
        let origin = format!("http://{}", listener.server_addr());
        let recordings: Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json"))?;
        let find = |name: &str| {
            recordings["scenarios"]
                .as_array()
                .unwrap()
                .iter()
                .find(|row| row["name"] == name)
                .expect("Outlook Mail success recording")
        };
        let fixture = find(name);
        let recovery = recovery.map(find);
        let input = fixture["input"].clone();
        let expected = recovery.unwrap_or(fixture)["expected"]["output"].clone();
        let recorded_marker = expected["idempotencyMarker"].as_str().map(str::to_owned);
        let exchanges = fixture["exchanges"].as_array().unwrap().clone();
        let mut schedule = Vec::new();
        if let Some(recovery) = recovery {
            let last = exchanges.len() - 1;
            schedule.extend(
                exchanges
                    .into_iter()
                    .enumerate()
                    .map(|(index, exchange)| (exchange, index == last)),
            );
            schedule.extend(
                recovery["exchanges"]
                    .as_array()
                    .unwrap()
                    .iter()
                    .cloned()
                    .map(|exchange| (exchange, false)),
            );
        } else if recorded_marker.is_some() {
            schedule.extend(exchanges.into_iter().map(|exchange| (exchange, false)));
        } else {
            schedule.push((exchanges[0].clone(), true));
            schedule.extend(exchanges.into_iter().map(|exchange| (exchange, false)));
        }
        let marker = Arc::new(Mutex::new(None));
        let accepted_marker = marker.clone();
        let server = thread::spawn(move || {
            for (mut exchange, should_retry) in schedule {
                let mut request = listener
                    .recv_timeout(Duration::from_secs(40))
                    .unwrap()
                    .expect("Outlook Mail provider request");
                assert_eq!(
                    request.method().as_str(),
                    exchange["method"].as_str().unwrap()
                );
                let (path, query) = request.url().split_once('?').unwrap_or((request.url(), ""));
                let expected_path = exchange["path"].as_str().unwrap();
                let is_send_action = expected_path.ends_with("/send");
                if is_app_only {
                    assert_eq!(
                        path,
                        format!(
                            "/v1.0/users/{MAILBOX}{}",
                            expected_path.strip_prefix("/me").unwrap()
                        )
                    );
                } else {
                    assert_eq!(path, format!("/v1.0{expected_path}"));
                }
                let mut received = BTreeMap::<String, Vec<String>>::new();
                for (key, value) in form_urlencoded::parse(query.as_bytes()) {
                    received
                        .entry(key.into_owned())
                        .or_default()
                        .push(value.into_owned());
                }
                if let Some(recorded_marker) = &recorded_marker {
                    let mut marker = accepted_marker.lock().unwrap();
                    if marker.is_none() {
                        let pattern = &received["$filter"][0];
                        let (_, tail) = pattern
                            .rsplit_once("ep/value eq '")
                            .expect("draft marker filter");
                        let draft_marker = tail.strip_suffix("')").expect("draft marker suffix");
                        let call_id = draft_marker.strip_prefix("dex-").expect("Dex draft marker");
                        dex_connectors_sdk::CallId::new(call_id)
                            .validate()
                            .expect("Dex Call ID");
                        *marker = Some(draft_marker.to_owned());
                    }
                    if let Some(actual) = marker.as_ref() {
                        exchange = serde_json::from_str(
                            &exchange.to_string().replace(recorded_marker, actual),
                        )
                        .unwrap();
                    }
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
                    let values = expected
                        .as_array()
                        .unwrap()
                        .iter()
                        .map(|value| value.as_str().unwrap())
                        .collect::<Vec<_>>();
                    assert_eq!(header.value.as_str(), values.join(", "));
                }
                if let Some(expected) = exchange.get("requestBody") {
                    let actual: Value = serde_json::from_reader(request.as_reader()).unwrap();
                    assert_eq!(expected, &actual);
                }
                if is_send_action {
                    let length = request
                        .headers()
                        .iter()
                        .find(|header| {
                            header
                                .field
                                .as_str()
                                .as_str()
                                .eq_ignore_ascii_case("Content-Length")
                        })
                        .expect("send action content length");
                    assert_eq!(length.value.as_str(), "0");
                }
                if exchange["transportFailure"] == "after-send" {
                    let mut writer = request.into_writer();
                    writer.write_all(b"HTTP/1.1\r\n").unwrap();
                    writer.flush().unwrap();
                    continue;
                }
                let status = if should_retry {
                    503
                } else {
                    exchange["status"].as_u64().unwrap() as u16
                };
                request
                    .respond(
                        Response::from_string(exchange["body"].as_str().unwrap())
                            .with_status_code(StatusCode(status)),
                    )
                    .unwrap();
            }
        });
        Ok(Self {
            input,
            expected,
            marker,
            origin,
            is_app_only,
            server,
        })
    }

    pub fn assert_output(&self, actual: Value) {
        let mut expected = self.expected.clone();
        if let Some(marker) = self.marker.lock().unwrap().as_ref() {
            expected["idempotencyMarker"] = json!(marker);
        }
        assert_eq!(actual, expected);
    }

    pub fn client(&self) -> Result<Arc<Client>, Box<dyn Error>> {
        let material = Credentials {
            auth_method: if self.is_app_only {
                "app-only"
            } else {
                "microsoft-oauth"
            }
            .into(),
            access_token: SecretString::new("OUTLOOK_CONFORMANCE_TOKEN"),
            refresh_token: SecretString::new(""),
            client_id: String::new(),
            client_secret: SecretString::new(""),
            tenant_id: String::new(),
        };
        let provider = StaticCredentialProvider::new(std::collections::HashMap::from([(
            ConnectionRef::new("microsoft", "outlook-mail-support"),
            material,
        )]));
        let config = Config {
            mailbox: if self.is_app_only {
                MAILBOX.into()
            } else {
                String::new()
            },
            ..Config::default()
        };
        Ok(Arc::new(Client::with_http_clients(
            config,
            Arc::new(provider),
            ProviderHttpClient::new(Duration::from_secs(20), AddressPolicy::PrivateNetworkHttp)?,
            ProviderHttpClient::new(Duration::from_secs(8), AddressPolicy::PublicHttps)?,
            Some(&self.origin),
        )?))
    }

    pub fn verify(self) {
        self.server
            .join()
            .expect("Outlook Mail provider assertions");
    }
}
