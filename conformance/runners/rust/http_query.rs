// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use std::collections::{BTreeMap, HashMap, VecDeque};
use std::sync::{Arc, Mutex};
use std::time::Duration;

use crate::{CONNECTOR_ID, ORIGIN, scenario_credentials};
use crate::{OPERATION_ID, QueryInput};

const FIXTURE: &str = concat!(env!("CARGO_MANIFEST_DIR"), "/tests/support/scenarios.json");
use dex_connectors_sdk::providerhttp::{
    ProviderHttpClient, ProviderHttpError, ProviderHttpRequest, ProviderHttpResponse,
    ProviderHttpTransport, ProviderTransportError, ResponseHeaders,
};
use dex_connectors_sdk::{
    Call, CallId, ConnectionRef, OperationRef, Query, QueryAttempt, StaticCredentialProvider,
};
use serde_json::{Value, json};

fn decoded_parameters(form: &[u8]) -> BTreeMap<String, Vec<String>> {
    let mut parameters: BTreeMap<String, Vec<String>> = BTreeMap::new();
    for (key, value) in form_urlencoded::parse(form) {
        parameters
            .entry(key.into_owned())
            .or_default()
            .push(value.into_owned());
    }
    parameters
}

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
        let (endpoint, query) = request.url.split_once('?').unwrap_or((&request.url, ""));
        assert_eq!(
            endpoint,
            format!("{}{}", self.origin, exchange["path"].as_str().unwrap()),
            "{}",
            self.scenario
        );
        let parameters = decoded_parameters(query.as_bytes());
        assert_eq!(
            json!(parameters),
            exchange.get("query").cloned().unwrap_or(json!({})),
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
        if let Some(form) = exchange.get("form") {
            assert_eq!(
                &json!(decoded_parameters(&request.body)),
                form,
                "{}",
                self.scenario
            );
        } else if let Some(body) = exchange.get("requestBody") {
            assert_eq!(
                &serde_json::from_slice::<Value>(&request.body).unwrap(),
                body,
                "{}",
                self.scenario
            );
        } else {
            assert!(request.body.is_empty(), "{}", self.scenario);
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

type Clock = Arc<dyn Fn() -> std::time::SystemTime + Send + Sync>;
type Credentials = Arc<StaticCredentialProvider<crate::connector::Credentials>>;
#[allow(dead_code)]
pub(super) fn replay_with<Q: Query<Input = QueryInput>>(
    build: impl Fn(&str, Credentials, ProviderHttpClient, usize, Clock) -> Q,
) {
    replay_matching(build, OPERATION_ID, ORIGIN, false);
}

#[allow(dead_code)]
pub(super) fn replay_at_origin<Q: Query>(
    operation_id: &str,
    origin: &str,
    build: impl Fn(&str, Credentials, ProviderHttpClient, usize, Clock) -> Q,
) where
    Q::Input: serde::de::DeserializeOwned,
{
    replay_matching(build, operation_id, origin, true);
}

fn replay_matching<Q: Query>(
    build: impl Fn(&str, Credentials, ProviderHttpClient, usize, Clock) -> Q,
    operation_id: &str,
    origin: &str,
    only_selected_operation: bool,
) where
    Q::Input: serde::de::DeserializeOwned,
{
    let fixture = std::env::var("CONNECTOR_CONFORMANCE_FIXTURE").unwrap_or_else(|_| FIXTURE.into());
    let document: Value = serde_json::from_slice(&std::fs::read(fixture).unwrap()).unwrap();
    let scenarios: Vec<_> = document["scenarios"]
        .as_array()
        .unwrap()
        .iter()
        .filter(|scenario| !only_selected_operation || scenario["operation"] == operation_id)
        .collect();
    assert!(!scenarios.is_empty());
    for scenario in scenarios {
        let name = scenario["name"].as_str().unwrap();
        assert!(scenario.get("pending").is_none(), "{name} is pending");
        assert_eq!(scenario["operation"], operation_id, "{name}");
        let recorded = Arc::new(RecordedProvider {
            scenario: name.into(),
            origin: origin.to_owned(),
            exchanges: Mutex::new(scenario["exchanges"].as_array().unwrap().clone().into()),
            requests: Mutex::new(0),
        });
        let connection = ConnectionRef::new(CONNECTOR_ID, CONNECTOR_ID);
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            connection.clone(),
            scenario_credentials(name),
        )]));
        let limit = if name == format!("{operation_id}-oversized") || name.ends_with("-smallLimit")
        {
            16
        } else {
            1 << 20
        };
        let http =
            ProviderHttpClient::with_transport(recorded.clone(), Duration::from_secs(15)).unwrap();
        let clock: Arc<dyn Fn() -> std::time::SystemTime + Send + Sync> =
            if let Some(wire) = scenario["fixedClock"].as_str() {
                let nanos = dex_connectors_sdk::Rfc3339NanoTimestamp::from_wire(wire)
                    .unwrap()
                    .unix_nanoseconds();
                let magnitude = nanos.unsigned_abs();
                let offset = Duration::new(
                    (magnitude / 1_000_000_000).try_into().unwrap(),
                    (magnitude % 1_000_000_000) as u32,
                );
                let instant = if nanos < 0 {
                    std::time::UNIX_EPOCH - offset
                } else {
                    std::time::UNIX_EPOCH + offset
                };
                Arc::new(move || instant)
            } else {
                Arc::new(std::time::SystemTime::now)
            };
        let operation = build(name, Arc::new(credentials), http, limit, clock);
        let call = Call::new(
            CallId::new(scenario["callId"].as_str().unwrap()),
            connection,
            OperationRef::new(CONNECTOR_ID, operation_id),
        )
        .unwrap();
        let input: Q::Input = serde_json::from_value(scenario["input"].clone()).unwrap();
        let intermediate = scenario["intermediate"]
            .as_array()
            .map(Vec::as_slice)
            .unwrap_or_default();
        assert_eq!(
            scenario["attempts"].as_u64().unwrap_or(1),
            intermediate.len() as u64 + 1,
            "{name}"
        );
        for decision in intermediate {
            let QueryAttempt::Retry {
                failure,
                retry_after_seconds,
            } = operation.invoke(&call, &input)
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
        let expected = &scenario["expected"];
        match operation.invoke(&call, &input) {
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
}

// JSON has one number type. Go may emit an integral float without a decimal point.
fn same_json_value(left: &Value, right: &Value) -> bool {
    match (left, right) {
        (Value::Number(a), Value::Number(b)) => {
            decimal_parts(&a.to_string()) == decimal_parts(&b.to_string())
        }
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

fn decimal_parts(number: &str) -> (bool, String, i64) {
    let (mantissa, exponent) = number
        .split_once(['e', 'E'])
        .map_or((number, 0), |(mantissa, exponent)| {
            (mantissa, exponent.parse::<i64>().expect("JSON exponent"))
        });
    let unsigned = mantissa.trim_start_matches('-');
    let (whole, fraction) = unsigned.split_once('.').unwrap_or((unsigned, ""));
    let digits = format!("{whole}{fraction}");
    let nonzero = digits.trim_start_matches('0');
    if nonzero.is_empty() {
        return (false, "0".into(), 0);
    }
    let significant = nonzero.trim_end_matches('0');
    (
        mantissa.starts_with('-'),
        significant.into(),
        exponent - fraction.len() as i64 + (nonzero.len() - significant.len()) as i64,
    )
}

#[test]
fn equivalent_json_numbers_preserve_precision_and_object_fields() {
    assert!(same_json_value(
        &json!({"v":[0,125]}),
        &json!({"v":[-0.0,1.25e2]})
    ));
    assert!(!same_json_value(
        &json!(9007199254740993_i64),
        &json!(9007199254740992.0)
    ));
    assert!(!same_json_value(&json!({"x":1}), &json!({"x":1,"y":0})));
}
