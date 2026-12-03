// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use std::collections::{BTreeMap, VecDeque};
use std::sync::{Arc, Mutex};
use std::time::Duration;

use dex_connector_heap::Client;

const ORIGIN: &str = "https://heapanalytics.com";
const FIXTURE: &str = concat!(env!("CARGO_MANIFEST_DIR"), "/tests/support/scenarios.json");
use dex_connectors_sdk::providerhttp::{
    ProviderHttpClient, ProviderHttpError, ProviderHttpRequest, ProviderHttpResponse,
    ProviderHttpTransport, ProviderTransportError, ResponseHeaders,
};
use dex_connectors_sdk::{
    Call, CallId, ConnectionRef, Mutation, OperationOutcome, OperationRef, run_mutation,
};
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
        if let Some(recorded) = exchange.get("requestBody") {
            assert_eq!(
                serde_json::from_slice::<Value>(&request.body).unwrap(),
                *recorded,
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
fn replay_go_heap_writes() {
    let fixture = std::env::var("CONNECTOR_CONFORMANCE_FIXTURE").unwrap_or_else(|_| FIXTURE.into());
    let document: Value = serde_json::from_slice(&std::fs::read(fixture).unwrap()).unwrap();
    let scenarios: Vec<_> = document["scenarios"].as_array().unwrap().iter().collect();
    assert!(!scenarios.is_empty());
    for scenario in scenarios {
        let name = scenario["name"].as_str().unwrap();
        if let Err(panic) = std::panic::catch_unwind(|| replay_scenario(scenario)) {
            // Several replay assertions do not carry the scenario name.
            eprintln!("conformance scenario {name} failed");
            std::panic::resume_unwind(panic);
        }
    }
}

fn replay_scenario(scenario: &Value) {
    let name = scenario["name"].as_str().unwrap();
    assert!(scenario.get("pending").is_none(), "{name} is pending");

    let recorded = Arc::new(RecordedProvider {
        scenario: name.into(),
        origin: ORIGIN,
        exchanges: Mutex::new(scenario["exchanges"].as_array().unwrap().clone().into()),
        requests: Mutex::new(0),
    });
    let connection = ConnectionRef::new("heap", "heap");
    let http =
        ProviderHttpClient::with_transport(recorded.clone(), Duration::from_secs(15)).unwrap();
    let client = Arc::new(Client::with_http_client(ORIGIN, 64, "12345".into(), http).unwrap());
    let operation = scenario["operation"].as_str().unwrap();
    let call = Call::new(
        CallId::new(scenario["callId"].as_str().unwrap()),
        connection,
        OperationRef::new("heap", operation),
    )
    .unwrap();
    match operation {
        "setUserProperties" => replay(client.set_user_properties(), &call, scenario),
        "setAccountProperties" => replay(client.set_account_properties(), &call, scenario),
        "trackEvent" => replay(client.track_event(), &call, scenario),
        _ => panic!("unsupported operation {operation}"),
    }
    let expected = &scenario["expected"];
    assert_eq!(expected["uncertain"], false, "{name}");
    assert_eq!(
        expected["requestCount"],
        *recorded.requests.lock().unwrap(),
        "{name}"
    );
    assert!(recorded.exchanges.lock().unwrap().is_empty(), "{name}");
}

fn replay<M: Mutation>(mutation: M, call: &Call<'_>, scenario: &Value)
where
    M::Input: serde::de::DeserializeOwned,
    M::Output: serde::Serialize,
{
    let input = serde_json::from_value(scenario["input"].clone()).unwrap();
    assert_eq!(
        mutation.idempotency_key(&call.id, &input).as_str(),
        scenario["idempotencyKey"].as_str().unwrap()
    );
    let expected = &scenario["expected"];
    match run_mutation(&mutation, call, &input) {
        OperationOutcome::Completed(result) => {
            assert_eq!(expected["retry"], false);
            assert_eq!(expected["branch"], result.branch);
            assert_eq!(expected["output"], json!(result.value));
            assert_eq!(
                expected["failureKind"],
                result
                    .failure
                    .map(|f| f.kind.to_string())
                    .unwrap_or_default()
            );
            assert_eq!(
                result.receipt.idempotency_key.as_str(),
                scenario["idempotencyKey"].as_str().unwrap()
            );
        }
        OperationOutcome::Retry(retry) => {
            assert_eq!(expected["retry"], true);
            assert_eq!(expected["failureKind"], retry.failure().kind.as_wire_str());
            assert_eq!(
                expected["retryAfterMs"].as_f64().unwrap(),
                retry.retry_after_seconds() * 1000.0
            );
        }
    }
}
