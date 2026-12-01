// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_superdurable_webhook::{
    Client, Config, Credentials, RequestReceivedTriggerConfiguration, WebhookRequestEvent,
    new_request_decoder,
};
use dex_connectors_sdk::{
    ConnectionRef, Rfc3339NanoTimestamp, SecretString, StaticCredentialProvider,
    webhooktrigger::WebhookRequest,
};
use std::{collections::HashMap, sync::Arc};
fn request(media: &str, body: &[u8]) -> WebhookRequest {
    WebhookRequest {
        url: "/receive".into(),
        body: body.into(),
        headers: vec![
            ("content-type".into(), media.into()),
            ("x-region".into(), "one".into()),
            ("x-region".into(), "two".into()),
            ("cookie".into(), "sensitive".into()),
        ],
        received_at: Rfc3339NanoTimestamp::from_wire("2026-01-10T16:00:00+08:00").unwrap(),
    }
}
fn filter(pointer: &str, values: &[&str]) -> RequestReceivedTriggerConfiguration {
    RequestReceivedTriggerConfiguration {
        match_pointer: pointer.into(),
        match_values: values.iter().map(|s| s.to_string()).collect(),
    }
}
#[test]
fn json_identity_and_filter_survive_serialization_without_rounding() {
    let config = Config {
        event_id_pointer: "/a~1b/0".into(),
        event_id_header: "X-ID".into(),
        forwarded_headers: vec!["x-region".into()],
        ..Default::default()
    };
    let decode = new_request_decoder(config).unwrap();
    let mut request = request(
        "Application/JSON; charset=utf-8",
        br#"{"a/b":[1.02100E+14],"t~y":true}"#,
    );
    let mut event = decode(&request).unwrap().unwrap();
    assert_eq!(event.id, "1.02100E+14");
    assert_eq!(event.occurred_at.as_wire_str(), "2026-01-10T08:00:00Z");
    assert_eq!(event.payload.headers.len(), 1);
    assert_eq!(event.payload.headers["X-Region"], "one, two");
    let bytes = serde_json::to_vec(&event.payload).unwrap();
    event.payload = serde_json::from_slice(&bytes).unwrap();
    for (pointer, value, accepted) in [
        ("/a~1b/0", "1.02100E+14", true),
        ("/a~1b/00", "1.02100E+14", false),
        ("/t~0y", "true", true),
        ("/missing", "", false),
    ] {
        assert_eq!(
            filter(pointer, &[value]).into_filter().unwrap().unwrap()(&event),
            accepted
        );
    }
    request.headers.push(("x-id".into(), "from-header".into()));
    assert_eq!(decode(&request).unwrap().unwrap().id, "from-header");
    for invalid in [" ", &"x".repeat(257), "é"] {
        request.headers.last_mut().unwrap().1 = invalid.into();
        assert!(decode(&request).is_err());
    }
}
#[test]
fn form_values_digest_fallback_and_invalid_requests() {
    let decode = new_request_decoder(Config {
        event_id_pointer: "/name/1".into(),
        ..Default::default()
    })
    .unwrap();
    let event = decode(&request(
        "application/x-www-form-urlencoded",
        b"name=a+b&name=c%2Bd",
    ))
    .unwrap()
    .unwrap();
    assert_eq!(event.id, "c+d");
    assert!(filter("/name/0", &["a b"]).into_filter().unwrap().unwrap()(
        &event
    ));
    let decode = new_request_decoder(Config::default()).unwrap();
    let null = decode(&request("application/json", b"null"))
        .unwrap()
        .unwrap();
    assert_eq!(
        null.id,
        "74234e98afe7498fb5daf1f36ac2d78acc339464f950703b8c019892f982b90b"
    );
    let stored: WebhookRequestEvent =
        serde_json::from_slice(&serde_json::to_vec(&null.payload).unwrap()).unwrap();
    assert_eq!(stored.json_body.unwrap().get(), "null");
    for (media, body) in [
        ("application/json", "{}{}"),
        ("application/json", ""),
        ("application/x-www-form-urlencoded", "a=%x"),
        ("application/x-www-form-urlencoded", "a=b;c=d"),
        ("text/plain", "{}"),
    ] {
        assert!(decode(&request(media, body.as_bytes())).is_err());
    }
    for (pointer, values) in [("", vec!["a"]), ("/field", vec![]), ("/a~3", vec!["a"])] {
        assert!(filter(pointer, &values).into_filter().is_err());
    }
}
#[test]
fn endpoint_runs_credential_verification_before_event_decoding() {
    let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
        ConnectionRef::new("webhook", "webhook-form"),
        Credentials {
            signing_secret: SecretString::new("local-secret"),
        },
    )])));
    let config = Config {
        verification: "sharedToken".into(),
        max_body_bytes: 4,
        ..Default::default()
    };
    let endpoint = Client::new(config, credentials)
        .unwrap()
        .request_received_endpoint("webhook-form")
        .unwrap();
    let headers = [
        ("content-type".into(), "application/json".into()),
        ("x-webhook-token".into(), "local-secret".into()),
    ];
    for (method, values, body, status) in [
        ("GET", &headers[..], b"{}".as_slice(), 405),
        ("POST", &headers[..], b"12345", 413),
        ("POST", &headers[..1], b"{}", 400),
        ("POST", &headers[..], b"{", 400),
    ] {
        assert_eq!(
            endpoint
                .handle_request(method, "/receive", values, body, None)
                .status,
            status
        );
    }
}
