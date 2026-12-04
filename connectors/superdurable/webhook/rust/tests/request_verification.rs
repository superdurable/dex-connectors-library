// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_superdurable_webhook::{Config, Credentials, new_request_verifier};
use dex_connectors_sdk::{
    Rfc3339NanoTimestamp, SecretString,
    trigger::{TriggerCancellation, TriggerError},
    webhooktrigger::{WebhookRequest, WebhookVerificationUnavailableError},
};

fn verify(
    config: Config,
    secret: &str,
    headers: &[(&str, &str)],
    body: &[u8],
    received: &str,
) -> Result<(), TriggerError> {
    let request = WebhookRequest {
        url: "/receive".into(),
        headers: headers
            .iter()
            .map(|(k, v)| (k.to_string(), v.to_string()))
            .collect(),
        body: body.into(),
        received_at: Rfc3339NanoTimestamp::from_wire(received).unwrap(),
    };
    new_request_verifier(config)?(
        &request,
        &Credentials {
            signing_secret: SecretString::new(secret),
        },
        &TriggerCancellation::new(),
    )
}
const RECEIVED: &str = "1970-01-01T00:01:00Z";
#[test]
fn verifies_hmac_from_original_bytes_in_both_encodings() {
    for (encoding, tag) in [
        (
            "hex",
            "cebaba593292593b9c411e62ce0d4992e1622a16828737d2af1077fca5333735",
        ),
        ("base64", "zrq6WTKSWTucQR5izg1JkuFiKhaChzfSrxB3/KUzNzU="),
    ] {
        let config = Config {
            signature_encoding: encoding.into(),
            signature_prefix: "sha256=".into(),
            ..Default::default()
        };
        let value = format!("sha256={tag}");
        let headers = [("x-signature-256", value.as_str())];
        assert!(verify(config.clone(), "test-key", &headers, b"{}", RECEIVED).is_ok());
        assert!(verify(config.clone(), "test-key", &headers, b"{ }", RECEIVED).is_err());
        assert!(
            verify(
                config,
                "test-key",
                &[("x-signature-256", tag)],
                b"{}",
                RECEIVED
            )
            .is_err()
        );
    }
}
#[test]
fn standard_webhooks_checks_rotation_key_format_and_tolerance_edges() {
    let config = Config {
        verification: "standardWebhooks".into(),
        timestamp_tolerance_seconds: 60,
        ..Default::default()
    };
    let headers = [
        ("webhook-id", "id"),
        ("webhook-timestamp", "0"),
        (
            "webhook-signature",
            "v2,junk v1,broken v1,kxm9qJByO9dPQDEM2zQydQg3kkpbwW3NouRc89sz3eo=",
        ),
    ];
    for key in ["test-key", "whsec_dGVzdC1rZXk="] {
        assert!(verify(config.clone(), key, &headers, b"{}", RECEIVED).is_ok());
        for time in ["1970-01-01T00:01:00.000000001Z", "1969-12-31T23:58:59Z"] {
            assert!(verify(config.clone(), key, &headers, b"{}", time).is_err());
        }
    }
    for key in ["", "whsec_%%%%"] {
        assert!(
            verify(config.clone(), key, &headers, b"{}", RECEIVED)
                .unwrap_err()
                .is::<WebhookVerificationUnavailableError>()
        );
    }
    assert!(
        !verify(config, "incorrect", &headers, b"{}", RECEIVED)
            .unwrap_err()
            .is::<WebhookVerificationUnavailableError>()
    );
}
#[test]
fn shared_token_uses_configured_header_and_exact_value() {
    let config = Config {
        verification: "sharedToken".into(),
        token_header: "X-Custom".into(),
        ..Default::default()
    };
    assert!(
        verify(
            config.clone(),
            "test-key",
            &[("x-custom", "test-key")],
            b"{}",
            RECEIVED
        )
        .is_ok()
    );
    for headers in [
        vec![],
        vec![("x-custom", " test-key")],
        vec![("x-webhook-token", "test-key")],
    ] {
        assert!(verify(config.clone(), "test-key", &headers, b"{}", RECEIVED).is_err());
    }
}
