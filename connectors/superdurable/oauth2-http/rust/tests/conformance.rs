// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_superdurable_oauth2_http::{Client, Config, Credentials};
use dex_connectors_sdk::providerhttp::{
    ProviderHttpClient, ProviderHttpError, ProviderHttpRequest, ProviderHttpResponse,
    ProviderHttpTransport, ProviderTransportError, ResponseHeaders,
};
use dex_connectors_sdk::{
    Call, CallId, ConnectionRef, OperationRef, SecretString, StaticCredentialProvider,
};
use serde_json::{Value, json};
use std::collections::{BTreeMap, HashMap};
use std::io::Cursor;
use std::sync::{Arc, Mutex};
use std::time::Duration;
use url::Url;

#[path = "support/mutation_attempts.rs"]
mod mutation_attempts;

const ORIGIN: &str = "http://127.0.0.1:12345";

struct RecordedProvider {
    rows: Vec<Value>,
    idempotency_header: String,
    counts: Mutex<(usize, usize)>,
}

impl ProviderHttpTransport for RecordedProvider {
    fn send(
        &self,
        request: &ProviderHttpRequest,
        _: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        let exchange = {
            let mut counts = self.counts.lock().unwrap();
            let exchange = self
                .rows
                .get(counts.0)
                .expect("unexpected OAuth HTTP request");
            counts.0 += 1;
            if exchange["transportFailure"] != "before-send" {
                counts.1 += 1;
            }
            exchange
        };
        let target = Url::parse(&request.url).unwrap();
        assert_eq!(target.origin(), Url::parse(ORIGIN).unwrap().origin());
        assert_eq!(
            target.path(),
            format!("/v1{}", exchange["path"].as_str().unwrap())
        );
        assert!(target.fragment().is_none());
        assert_eq!(request.method, exchange["method"].as_str().unwrap());
        let mut query = BTreeMap::<String, Vec<String>>::new();
        for (name, value) in target.query_pairs() {
            query
                .entry(name.into_owned())
                .or_default()
                .push(value.into_owned());
        }
        assert_eq!(
            json!(query),
            exchange.get("query").cloned().unwrap_or(json!({}))
        );
        let mut headers: BTreeMap<_, _> = request
            .headers
            .iter()
            .map(|(name, value)| (name.as_str(), vec![value.as_str()]))
            .collect();
        let key = if self.idempotency_header.is_empty() {
            None
        } else {
            let name = headers
                .keys()
                .copied()
                .find(|name| name.eq_ignore_ascii_case(&self.idempotency_header));
            name.and_then(|name| headers.remove(name))
        };
        match exchange["keyMode"].as_str().unwrap() {
            "absent" => assert!(key.is_none()),
            "derived" => assert_eq!(key.unwrap(), [exchange["derivedKey"].as_str().unwrap()]),
            _ => panic!("invalid Go idempotency key mode"),
        }
        assert_eq!(json!(headers), exchange["requestHeaders"]);
        match exchange.get("requestBody") {
            None => assert!(request.body.is_empty()),
            Some(Value::String(text)) => assert_eq!(request.body, text.as_bytes()),
            Some(body) => assert_eq!(
                &serde_json::from_slice::<Value>(&request.body).unwrap(),
                body
            ),
        }
        if let Some(phase) = exchange["transportFailure"].as_str() {
            return Err(ProviderHttpError::Transport(ProviderTransportError::new(
                phase == "before-send",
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
            Box::new(Cursor::new(
                exchange["body"]
                    .as_str()
                    .unwrap_or_default()
                    .as_bytes()
                    .to_vec(),
            )),
        ))
    }
}

#[test]
fn replays_go_operation_scenarios() {
    let fixture = std::env::var("CONNECTOR_CONFORMANCE_FIXTURE").unwrap_or_else(|_| {
        "../../../../conformance/connectors/superdurable/oauth2-http/scenarios.json".into()
    });
    let fixture: Value = serde_json::from_slice(&std::fs::read(fixture).unwrap()).unwrap();
    let scenarios = fixture["scenarios"].as_array().unwrap();
    assert!(!scenarios.is_empty());
    for scenario in scenarios {
        let outcome = std::panic::catch_unwind(|| replay(scenario));
        if let Err(panic) = outcome {
            // Transport assertions do not carry the scenario name.
            eprintln!("conformance scenario {} failed", scenario["name"]);
            std::panic::resume_unwind(panic);
        }
    }
}

fn replay(scenario: &Value) {
    assert!(scenario.get("pending").is_none());
    // The replay transport owns its fixture because the SDK may hold the shared transport.
    let provider = Arc::new(RecordedProvider {
        rows: scenario["exchanges"].as_array().unwrap().clone(),
        idempotency_header: scenario["input"]["idempotencyKeyHeader"]
            .as_str()
            .unwrap_or_default()
            .to_owned(),
        counts: Mutex::new((0, 0)),
    });
    let operation = scenario["operation"].as_str().unwrap();
    let connection = ConnectionRef::new("oauth2-http", "oauth2-http");
    let credential = Credentials {
        client_id: "test-client".into(),
        client_secret: SecretString::new("test-client-secret"),
        access_token: SecretString::new("conformance-access-token"),
        refresh_token: SecretString::new("test-refresh-token"),
    };
    let client = Arc::new(
        Client::with_http_client(
            Config {
                authorization_endpoint: format!("{ORIGIN}/authorize"),
                token_endpoint: format!("{ORIGIN}/token"),
                api_base_url: format!("{ORIGIN}/v1"),
                scopes: vec!["profile".into()],
                ..Config::default()
            },
            Arc::new(StaticCredentialProvider::new(HashMap::from([(
                connection.clone(),
                credential,
            )]))),
            ProviderHttpClient::with_transport(provider.clone(), Duration::from_secs(12)).unwrap(),
        )
        .unwrap(),
    );
    let call = Call::new(
        CallId::new(scenario["callId"].as_str().unwrap()),
        connection,
        OperationRef::new("oauth2-http", operation),
    )
    .unwrap();
    let counts = || *provider.counts.lock().unwrap();
    match operation {
        "sendRequest" => {
            mutation_attempts::replay(client.send_request(), &call, scenario, counts, Value::eq)
        }
        "postNonIdempotent" => mutation_attempts::replay(
            client.post_non_idempotent(),
            &call,
            scenario,
            counts,
            Value::eq,
        ),
        _ => panic!("unexpected OAuth HTTP operation"),
    }
}
