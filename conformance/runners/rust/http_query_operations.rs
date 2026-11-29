// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use std::collections::{BTreeMap, VecDeque};
use std::sync::{Arc, Mutex};
use std::time::Duration;

const FIXTURE: &str = concat!(env!("CARGO_MANIFEST_DIR"), "/tests/support/scenarios.json");
use dex_connectors_sdk::providerhttp::{
    ProviderHttpClient, ProviderHttpError, ProviderHttpRequest, ProviderHttpResponse,
    ProviderHttpTransport, ProviderTransportError, ResponseHeaders,
};
use dex_connectors_sdk::{Call, CallId, ConnectionRef, OperationRef, Query, QueryAttempt};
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

// Go records URL.Path after percent-decoding. A literal plus remains part of the path.
fn decoded_path(path: &str) -> String {
    let mut decoded = Vec::with_capacity(path.len());
    let mut bytes = path.bytes();
    while let Some(byte) = bytes.next() {
        if byte == b'%' {
            let mut hex = || {
                char::from(bytes.next().expect("truncated escape"))
                    .to_digit(16)
                    .expect("invalid escape") as u8
            };
            decoded.push((hex() << 4) | hex());
        } else {
            assert!(byte > b' ' && byte != b'#', "unescaped path byte");
            decoded.push(byte);
        }
    }
    String::from_utf8(decoded).expect("UTF-8 provider path")
}

struct RecordedProvider {
    exchanges: Mutex<VecDeque<Value>>,
    requests: Mutex<usize>,
    scenario: String,
    origin: &'static str,
    check_content: fn(&ProviderHttpRequest, &Value, &str),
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
            decoded_path(
                endpoint
                    .strip_prefix(self.origin)
                    .expect("provider endpoint")
            ),
            exchange["path"].as_str().unwrap(),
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
        (self.check_content)(request, &exchange, &self.scenario);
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

fn check_request_content(request: &ProviderHttpRequest, exchange: &Value, scenario: &str) {
    let headers: BTreeMap<_, _> = request
        .headers
        .iter()
        .map(|(key, value)| (key, vec![value]))
        .collect();
    assert_eq!(json!(headers), exchange["requestHeaders"], "{}", scenario);
    if let Some(form) = exchange.get("form") {
        assert_eq!(
            &json!(decoded_parameters(&request.body)),
            form,
            "{}",
            scenario
        );
    } else if let Some(body) = exchange.get("requestBody") {
        let actual = serde_json::from_slice::<Value>(&request.body).unwrap();
        assert!(
            same_json_value(body, &actual),
            "{scenario}: expected {body}, got {actual}"
        );
    } else {
        assert!(request.body.is_empty(), "{}", scenario);
    }
}

pub struct Scenario<'a> {
    pub name: &'a str,
    pub operation_id: &'a str,
    pub connection: ConnectionRef,
    pub http: ProviderHttpClient,
    document: &'a Value,
    recorded: Arc<RecordedProvider>,
    call: Call<'a>,
}

pub fn replay(connector: &str, origin: &'static str, run: impl Fn(Scenario<'_>)) {
    replay_with_content_check(connector, origin, check_request_content, run);
}

pub(super) fn replay_with_content_check(
    connector: &str,
    origin: &'static str,
    check_content: fn(&ProviderHttpRequest, &Value, &str),
    run: impl Fn(Scenario<'_>),
) {
    let fixture = std::env::var("CONNECTOR_CONFORMANCE_FIXTURE").unwrap_or_else(|_| FIXTURE.into());
    let document: Value = serde_json::from_slice(&std::fs::read(fixture).unwrap()).unwrap();
    let scenarios = document["scenarios"].as_array().unwrap();
    assert!(!scenarios.is_empty());
    for scenario in scenarios {
        let name = scenario["name"].as_str().unwrap();
        assert!(scenario.get("pending").is_none(), "{name} is pending");
        let operation_id = scenario["operation"].as_str().unwrap();
        let recorded = Arc::new(RecordedProvider {
            scenario: name.into(),
            origin,
            check_content,
            exchanges: Mutex::new(scenario["exchanges"].as_array().unwrap().clone().into()),
            requests: Mutex::new(0),
        });
        let connection = ConnectionRef::new(connector, connector);
        let http =
            ProviderHttpClient::with_transport(recorded.clone(), Duration::from_secs(15)).unwrap();
        let call = Call::new(
            CallId::new(scenario["callId"].as_str().unwrap()),
            connection.clone(),
            OperationRef::new(connector, operation_id),
        )
        .unwrap();
        run(Scenario {
            name,
            operation_id,
            connection,
            http,
            document: scenario,
            recorded,
            call,
        });
    }
}

impl Scenario<'_> {
    pub fn check<Q: Query>(&self, operation: Q)
    where
        Q::Input: serde::de::DeserializeOwned,
    {
        self.check_decisions(|call, input| operation.invoke(call, input));
    }

    /// Replay a safe Mutation with its Go-recorded provider key and disposition.
    #[allow(dead_code)]
    pub fn check_repeatable_write<M: dex_connectors_sdk::Mutation>(&self, operation: M)
    where
        M::Input: serde::de::DeserializeOwned,
    {
        use dex_connectors_sdk::MutationAttempt;
        self.check_decisions(|call, input| {
            let key = operation.idempotency_key(&call.id, input);
            assert_eq!(
                self.document["idempotencyKey"],
                key.as_str(),
                "{}",
                self.name
            );
            let mut keyed = Call::new(
                call.id.clone(),
                call.connection.clone(),
                call.operation.clone(),
            )
            .unwrap();
            keyed.idempotency_key = key.clone();
            match operation.invoke(&keyed, input) {
                MutationAttempt::Branch {
                    branch,
                    value,
                    receipt,
                    failure,
                } => {
                    if !receipt.call_id.is_empty() {
                        assert_eq!(receipt.idempotency_key, key, "{}", self.name);
                    }
                    QueryAttempt::branch(branch, value, receipt, failure)
                }
                MutationAttempt::Retry {
                    failure,
                    retry_after_seconds,
                } => QueryAttempt::retry(failure, retry_after_seconds),
                MutationAttempt::Uncertain { .. } => {
                    panic!("safe mutation returned uncertain: {}", self.name)
                }
            }
        });
    }

    fn check_decisions<I: serde::de::DeserializeOwned, O: serde::Serialize>(
        &self,
        invoke: impl Fn(&Call<'_>, &I) -> QueryAttempt<O>,
    ) {
        let scenario = self.document;
        let recorded = &self.recorded;
        let call = &self.call;
        let name = scenario["name"].as_str().unwrap();
        let input = serde_json::from_value(scenario["input"].clone()).unwrap();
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
            } = invoke(call, &input)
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
                scenario["exchanges"].as_array().unwrap().len()
                    - recorded.exchanges.lock().unwrap().len(),
                "{name}"
            );
        }
        let expected = &scenario["expected"];
        match invoke(call, &input) {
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

// Go can encode an integral float without a decimal point.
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
