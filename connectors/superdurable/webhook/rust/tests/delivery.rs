// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_superdurable_webhook::{Client, Config, Credentials, SendEventInput};
use dex_connectors_sdk::{
    CallId, ConnectionRef, FailureKind, OperationOutcome, OperationRef, SecretString,
    StaticCredentialProvider, connectormock::ReplayStepAttempt, providerhttp::*, run_mutation,
};
use std::{
    collections::HashMap,
    io::Cursor,
    sync::{Arc, Mutex},
    time::{Duration, UNIX_EPOCH},
};
struct Receiver(Mutex<Vec<Vec<u8>>>);
impl ProviderHttpTransport for Receiver {
    fn send(
        &self,
        r: &ProviderHttpRequest,
        _: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        self.0.lock().unwrap().push(r.body.clone());
        Ok(ProviderHttpResponse::new(
            422,
            ResponseHeaders::new(vec![]),
            Box::new(Cursor::new(vec![])),
        ))
    }
}
#[test]
fn preserves_raw_payload_and_retries_a_late_refusal_or_defect() {
    let connection = ConnectionRef::new("webhook", "webhook-form");
    let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
        connection.clone(),
        Credentials {
            signing_secret: SecretString::new("whsec_c2VjcmV0"),
        },
    )])));
    let receiver = Arc::new(Receiver(Default::default()));
    let client = Arc::new(
        Client::with_http_client(
            Config {
                delivery_url: "https://receiver.example/events".into(),
                ..Default::default()
            },
            credentials,
            ProviderHttpClient::with_transport(receiver.clone(), Duration::from_secs(3)).unwrap(),
            Arc::new(|| UNIX_EPOCH),
        )
        .unwrap(),
    );
    let operation = client.send_event();
    let input: SendEventInput =
        serde_json::from_str(r#"{"payload":{ "a": 1e-3, "a" : "two" }}"#).unwrap();
    for (attempt, input, expected) in [
        (1, input.clone(), "rejected"),
        (2, input, "retry"),
        (2, SendEventInput::default(), "invalid"),
        (
            1,
            serde_json::from_str(r#"{"payload":null}"#).unwrap(),
            "rejected",
        ),
    ] {
        let step = ReplayStepAttempt::new("signed", attempt, None).unwrap();
        let call = step
            .new_call(
                CallId::new("52266001-7000-4000-8000-000000000001"),
                connection.clone(),
                OperationRef::new("webhook", "sendEvent"),
            )
            .unwrap();
        match run_mutation(&operation, &call, &input) {
            OperationOutcome::Completed(result) => {
                assert_eq!(result.branch, expected);
                assert_eq!(
                    result.receipt.provider_object_id,
                    "msg_52266001700040008000000000000001"
                );
            }
            OperationOutcome::Retry(err) => assert_eq!(
                err.failure().kind,
                match expected {
                    "retry" => FailureKind::Protocol,
                    "invalid" => FailureKind::Validation,
                    _ => panic!("unexpected retry"),
                }
            ),
        }
    }
    assert_eq!(
        *receiver.0.lock().unwrap(),
        vec![
            br#"{ "a": 1e-3, "a" : "two" }"#.to_vec(),
            br#"{ "a": 1e-3, "a" : "two" }"#.to_vec(),
            b"null".to_vec()
        ]
    );
}
#[test]
fn rejects_delivery_urls_and_credential_forwarding_before_dispatch() {
    let credentials = Arc::new(StaticCredentialProvider::new(HashMap::new()));
    for url in [
        "http://receiver.example",
        "https://u@receiver.example",
        "https://receiver.example/#hidden",
        "https://receiver.example/a b",
    ] {
        assert!(
            Client::new(
                Config {
                    delivery_url: url.into(),
                    ..Default::default()
                },
                credentials.clone()
            )
            .is_err()
        );
    }
    for header in [
        "authorization",
        "COOKIE",
        "x-private-key",
        "Webhook-Signature",
    ] {
        assert!(
            Client::new(
                Config {
                    signature_header: "X-Private-Key".into(),
                    forwarded_headers: vec![header.into()],
                    ..Default::default()
                },
                credentials.clone()
            )
            .is_err()
        );
    }
}
