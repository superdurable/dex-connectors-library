// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Replay Go-recorded provider requests and Dex SDK outcomes of generateText.

use std::collections::{BTreeMap, HashMap, VecDeque};
use std::sync::{Arc, Mutex};
use std::time::Duration;

use dex_connector_superdurable_llm::GenerateTextQuery;
use dex_connector_superdurable_llm::connection::GenerationConnection;
use dex_connectors_sdk::connectormock::ReplayStepAttempt;
use dex_connectors_sdk::providerhttp::{
    ProviderHttpClient, ProviderHttpError, ProviderHttpRequest, ProviderHttpResponse,
    ProviderHttpTransport, ProviderTransportError, ResponseHeaders,
};
use dex_connectors_sdk::textgen::TextGenerationRequest;
use dex_connectors_sdk::{
    CallId, ConnectionRef, OperationRef, Query, QueryAttempt, SecretString,
    StaticCredentialProvider,
};
use serde_json::{Value, json};

const FIXTURE: &str = concat!(env!("CARGO_MANIFEST_DIR"), "/tests/support/scenarios.json");
const CONNECTOR_ID: &str = "llm";
const OPERATION_ID: &str = "generateText";
const KEY: &str = "sk-llm-conformance-key";

struct RecordedProvider {
    exchanges: Mutex<VecDeque<Value>>,
    requests: Mutex<usize>,
    scenario: String,
    origin: String,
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
        assert_eq!(
            request.url,
            format!("{}{}", self.origin, exchange["path"].as_str().unwrap()),
            "{}",
            self.scenario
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
        match exchange.get("requestBody") {
            Some(body) => assert!(
                same_json_value(body, &serde_json::from_slice(&request.body).unwrap()),
                "{}: expected request {body}",
                self.scenario
            ),
            None => assert!(request.body.is_empty(), "{}", self.scenario),
        }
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

/// Select the connection and its request origin by scenario name, as the Go adapter does.
fn scenario_connection(name: &str) -> (Value, &'static str) {
    if name.starts_with("anthropic-compatible-") {
        let origin = "https://gateway.example/anthropic";
        let configuration = json!({
            "provider": "anthropic-compatible", "baseUrl": origin, "model": "gateway-model",
        });
        return (configuration, origin);
    }
    if name.starts_with("openai-compatible-responses-") {
        let origin = "https://gateway.example/v1";
        let configuration = json!({
            "provider": "openai-compatible", "baseUrl": origin, "model": "gateway-model",
            "openaiCompatibleApi": "responses",
        });
        return (configuration, origin);
    }
    (
        json!({"provider": "openai", "model": "gpt-6-sol"}),
        "https://api.openai.com/v1",
    )
}

#[test]
fn replays_go_recorded_scenarios() {
    let fixture = std::env::var("CONNECTOR_CONFORMANCE_FIXTURE").unwrap_or_else(|_| FIXTURE.into());
    let document: Value = serde_json::from_slice(&std::fs::read(fixture).unwrap()).unwrap();
    let scenarios = document["scenarios"].as_array().unwrap();
    assert!(!scenarios.is_empty());
    for scenario in scenarios {
        replay_scenario(scenario);
    }
}

fn replay_scenario(scenario: &Value) {
    let name = scenario["name"].as_str().unwrap();
    assert!(scenario.get("pending").is_none(), "{name} is pending");
    assert_eq!(scenario["operation"], OPERATION_ID, "{name}");
    let (configuration, origin) = scenario_connection(name);
    let recorded = Arc::new(RecordedProvider {
        scenario: name.into(),
        origin: origin.to_owned(),
        exchanges: Mutex::new(scenario["exchanges"].as_array().unwrap().clone().into()),
        requests: Mutex::new(0),
    });
    let http =
        ProviderHttpClient::with_transport(recorded.clone(), Duration::from_secs(15)).unwrap();
    let connection = ConnectionRef::new(CONNECTOR_ID, CONNECTOR_ID);
    let credentials = StaticCredentialProvider::new(HashMap::from([(
        connection.clone(),
        SecretString::new(KEY),
    )]));
    let query = GenerateTextQuery::new(
        GenerationConnection::from_configuration_with_http_client(configuration, http).unwrap(),
        Arc::new(credentials),
    );
    let input: TextGenerationRequest = serde_json::from_value(scenario["input"].clone()).unwrap();
    let intermediate = scenario["intermediate"]
        .as_array()
        .map(Vec::as_slice)
        .unwrap_or_default();
    assert_eq!(
        scenario["attempts"].as_u64().unwrap_or(1),
        intermediate.len() as u64 + 1,
        "{name}"
    );
    for (index, decision) in intermediate.iter().enumerate() {
        let step = ReplayStepAttempt::new("llm-conformance-flow", index as u32 + 1, None).unwrap();
        let call = step
            .new_call(
                CallId::new(scenario["callId"].as_str().unwrap()),
                connection.clone(),
                OperationRef::new(CONNECTOR_ID, OPERATION_ID),
            )
            .unwrap();
        let QueryAttempt::Retry {
            failure,
            retry_after_seconds,
        } = query.invoke(&call, &input)
        else {
            panic!("{name} did not retry")
        };
        assert_eq!(
            decision["failureKind"],
            failure.kind.as_wire_str(),
            "{name}"
        );
        assert_eq!(
            decision["retryAfterMs"].as_f64().unwrap(),
            retry_after_seconds * 1000.0,
            "{name}"
        );
        assert_eq!(
            decision["exchangeCount"],
            *recorded.requests.lock().unwrap(),
            "{name}"
        );
    }
    let step = ReplayStepAttempt::new("llm-conformance-flow", intermediate.len() as u32 + 1, None)
        .unwrap();
    let call = step
        .new_call(
            CallId::new(scenario["callId"].as_str().unwrap()),
            connection,
            OperationRef::new(CONNECTOR_ID, OPERATION_ID),
        )
        .unwrap();
    let expected = &scenario["expected"];
    match query.invoke(&call, &input) {
        QueryAttempt::Branch {
            branch,
            value,
            failure,
            ..
        } => {
            assert_eq!(expected["retryAfterMs"], 0, "{name}");
            assert_eq!(expected["retry"], false, "{name}");
            assert_eq!(expected["branch"], branch, "{name}");
            let actual = json!(value);
            assert!(
                same_json_value(&expected["output"], &actual),
                "{name}: expected {}, got {actual}",
                expected["output"]
            );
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
    assert_eq!(expected["uncertain"], false, "{name}");
    assert_eq!(
        expected["requestCount"],
        *recorded.requests.lock().unwrap(),
        "{name}"
    );
    assert!(recorded.exchanges.lock().unwrap().is_empty(), "{name}");
}

// JSON has one number type. Go may emit an integral float without a decimal point.
fn same_json_value(left: &Value, right: &Value) -> bool {
    match (left, right) {
        (Value::Number(a), Value::Number(b)) => a.as_f64().is_some_and(|a| b.as_f64() == Some(a)),
        (Value::Object(a), Value::Object(b)) => {
            a.len() == b.len()
                && a.iter().all(|(key, value)| {
                    b.get(key)
                        .is_some_and(|other| same_json_value(value, other))
                })
        }
        (Value::Array(a), Value::Array(b)) => {
            a.len() == b.len()
                && a.iter()
                    .zip(b)
                    .all(|(left, right)| same_json_value(left, right))
        }
        _ => left == right,
    }
}
