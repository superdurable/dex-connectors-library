// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use std::collections::{BTreeMap, HashMap, VecDeque};
use std::sync::{Arc, Mutex};
use std::time::Duration;

use dex_connector_tmdb::Client;
use dex_connectors_sdk::SecretString;
const CONNECTOR_ID: &str = "tmdb";
const ORIGIN: &str = "https://api.themoviedb.org";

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
            format!("{}{}", ORIGIN, exchange["path"].as_str().unwrap()),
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

#[test]
fn replay_go_recordings() {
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
            exchanges: Mutex::new(scenario["exchanges"].as_array().unwrap().clone().into()),
            requests: Mutex::new(0),
        });
        let connection = ConnectionRef::new(CONNECTOR_ID, CONNECTOR_ID);
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            connection.clone(),
            SecretString::new(if name == "searchTV-missing-key" {
                ""
            } else {
                "test-secret-token"
            }),
        )]));
        let http =
            ProviderHttpClient::with_transport(recorded.clone(), Duration::from_secs(15)).unwrap();
        let client = Arc::new(
            Client::with_http_client(
                "https://api.themoviedb.org/3",
                if name == "getMovie-oversized" {
                    16
                } else {
                    2097152
                },
                Arc::new(credentials),
                http,
            )
            .unwrap(),
        );
        let call = Call::new(
            CallId::new(scenario["callId"].as_str().unwrap()),
            connection,
            OperationRef::new(CONNECTOR_ID, operation_id),
        )
        .unwrap();
        match operation_id {
            "searchMovies" => check_attempts(scenario, &call, &recorded, client.search_movies()),
            "getMovie" => check_attempts(scenario, &call, &recorded, client.get_movie()),
            "searchTV" => check_attempts(scenario, &call, &recorded, client.search_tv()),
            "getTV" => check_attempts(scenario, &call, &recorded, client.get_tv()),
            "searchPeople" => check_attempts(scenario, &call, &recorded, client.search_people()),
            "getPerson" => check_attempts(scenario, &call, &recorded, client.get_person()),
            _ => panic!("Unexpected operation {operation_id}"),
        }
    }
}

fn check_attempts<Q: Query>(
    scenario: &Value,
    call: &Call<'_>,
    recorded: &RecordedProvider,
    operation: Q,
) where
    Q::Input: serde::de::DeserializeOwned,
{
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
        } = operation.invoke(call, &input)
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
            let actual = json!(value);
            assert!(
                expected["output"] == actual,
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
