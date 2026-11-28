// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use std::collections::{BTreeMap, VecDeque};
use std::sync::{Arc, Mutex};
use std::time::Duration;

use dex_connector_qihoo360::Client;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
const ORIGIN: &str = "https://api.360.cn";
const FIXTURE: &str = concat!(env!("CARGO_MANIFEST_DIR"), "/tests/support/scenarios.json");
use dex_connectors_sdk::providerhttp::{
    ProviderHttpError, ProviderHttpRequest, ProviderHttpResponse, ProviderHttpTransport,
    ProviderTransportError, ResponseHeaders,
};
use dex_connectors_sdk::{Call, CallId, ConnectionRef, OperationRef, Query, QueryAttempt};
use serde_json::{Value, json};

struct RecordedProvider {
    exchanges: Mutex<VecDeque<Value>>,
    requests: Mutex<usize>,
    scenario: String,
    origin: &'static str,
}

impl ProviderHttpTransport for RecordedProvider {
    fn send(
        &self,
        request: &ProviderHttpRequest,
        _: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        let exchange = self
            .exchanges
            .lock()
            .unwrap()
            .pop_front()
            .expect(&self.scenario);
        assert_eq!(exchange["keyMode"], "absent", "{}", self.scenario);
        assert_eq!(exchange["method"], request.method, "{}", self.scenario);
        let (endpoint, query) = request.url.split_once('?').unwrap_or((&request.url, ""));
        assert_eq!(
            endpoint,
            format!("{}{}", self.origin, exchange["path"].as_str().unwrap()),
            "{}",
            self.scenario
        );
        assert!(query.is_empty());
        assert_eq!(
            exchange["requestBody"],
            serde_json::from_slice::<Value>(&request.body).unwrap()
        );
        let headers: BTreeMap<_, _> = request
            .headers
            .iter()
            .map(|(key, value)| (key, vec![value]))
            .collect();
        assert_eq!(
            json!(headers),
            exchange["requestHeaders"],
            "{}",
            self.scenario
        );

        if exchange["transportFailure"] == "before-send" {
            return Err(ProviderHttpError::Transport(ProviderTransportError::new(
                true,
            )));
        }
        *self.requests.lock().unwrap() += 1;
        if exchange["transportFailure"] == "after-send" {
            return Err(ProviderHttpError::Transport(ProviderTransportError::new(
                false,
            )));
        }
        let headers = exchange["headers"]
            .as_object()
            .unwrap()
            .iter()
            .map(|(name, value)| (name.clone(), value.as_str().unwrap().to_owned()))
            .collect();
        Ok(ProviderHttpResponse::new(
            exchange["status"].as_u64().unwrap() as u16,
            ResponseHeaders::new(headers),
            Box::new(std::io::Cursor::new(
                exchange["body"].as_str().unwrap_or("").as_bytes().to_vec(),
            )),
        ))
    }
}

#[test]
fn replay_go_recordings() {
    let fixture = std::env::var("CONNECTOR_CONFORMANCE_FIXTURE").unwrap_or_else(|_| FIXTURE.into());
    let document: Value = serde_json::from_slice(&std::fs::read(fixture).unwrap()).unwrap();
    let scenarios: Vec<_> = document["scenarios"].as_array().unwrap().iter().collect();
    assert!(!scenarios.is_empty());
    for scenario in scenarios {
        let name = scenario["name"].as_str().unwrap();
        assert!(scenario.get("pending").is_none(), "{name} is pending");

        let recorded = Arc::new(RecordedProvider {
            scenario: name.into(),
            origin: ORIGIN,
            exchanges: Mutex::new(scenario["exchanges"].as_array().unwrap().clone().into()),
            requests: Mutex::new(0),
        });
        let connection = ConnectionRef::new("qihoo360", "qihoo360");
        let credentials = SecretString::new(if name.ends_with("-defect") {
            ""
        } else {
            "REDACTED_QIHOO_API_KEY"
        });
        let provider = Arc::new(StaticCredentialProvider::new(
            std::collections::HashMap::from([(connection.clone(), credentials)]),
        ));
        let client = Arc::new(
            Client::with_transport(
                dex_connector_qihoo360::Config {
                    max_response_bytes: if name.ends_with("-oversized") {
                        64
                    } else {
                        2097152
                    },
                    ..Default::default()
                },
                provider,
                Some(recorded.clone()),
            )
            .unwrap(),
        );
        let operation = scenario["operation"].as_str().unwrap();
        let call = Call::new(
            CallId::new(scenario["callId"].as_str().unwrap()),
            connection,
            OperationRef::new("qihoo360", operation),
        )
        .unwrap();
        assert_eq!(operation, "generateText");
        replay(client.generate_text(), &call, scenario);
        let expected = &scenario["expected"];
        assert_eq!(expected["uncertain"], false, "{name}");
        assert_eq!(
            expected["requestCount"],
            *recorded.requests.lock().unwrap(),
            "{name}"
        );
        assert!(recorded.exchanges.lock().unwrap().is_empty(), "{name}");
    }
}

fn replay<Q: Query>(operation: Q, call: &Call<'_>, scenario: &Value)
where
    Q::Input: serde::de::DeserializeOwned,
    Q::Output: serde::Serialize,
{
    let name = scenario["name"].as_str().unwrap();
    let input = serde_json::from_value(scenario["input"].clone()).unwrap();
    let expected = &scenario["expected"];
    match operation.invoke(call, &input) {
        QueryAttempt::Branch {
            branch,
            value,
            failure,
            ..
        } => {
            assert_eq!(expected["retryAfterMs"], 0, "{name}");
            assert_eq!(expected["retry"], false, "{name}");
            assert_eq!(expected["branch"], branch, "{name}");
            assert_eq!(expected["output"], json!(value), "{name}");
            assert_eq!(
                expected["failureKind"],
                failure
                    .map(|failure| failure.kind.to_string())
                    .unwrap_or_default(),
                "{name}"
            );
        }
        QueryAttempt::Retry {
            failure,
            retry_after_seconds,
        } => {
            assert_eq!(expected["branch"], "", "{name}");
            assert_eq!(expected["retry"], true, "{name}");
            assert_eq!(
                expected["failureKind"],
                failure.kind.as_wire_str(),
                "{name}"
            );
            assert_eq!(
                expected["retryAfterMs"].as_f64().unwrap(),
                retry_after_seconds * 1000.0,
                "{name}"
            );
        }
    }
}

#[test]
fn validates_model_and_response_limit_before_dispatch() {
    let credentials = Arc::new(StaticCredentialProvider::new(
        std::collections::HashMap::new(),
    ));
    let build = |model: &str, bytes| {
        Client::new(
            dex_connector_qihoo360::Config {
                model: model.into(),
                max_response_bytes: bytes,
                ..Default::default()
            },
            credentials.clone(),
        )
    };
    assert!(build("", 16 << 20).is_ok());
    assert!(build("model with space", 1024).is_err());
    assert!(build("model", (16 << 20) + 1).is_err());
    assert!(build("organization/model", 1024).is_ok());
}
