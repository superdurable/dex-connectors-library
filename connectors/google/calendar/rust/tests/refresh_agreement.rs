// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use base64::{
    Engine,
    engine::general_purpose::{STANDARD, URL_SAFE_NO_PAD},
};
use dex_connector_google_calendar::Credentials;
use dex_connectors_sdk::oauthtoken::{ManifestCredential, ManifestCredentialRefreshDriver};
use dex_connectors_sdk::providerhttp::*;
use dex_connectors_sdk::{
    CredentialRefreshDriver, CredentialRefreshState, Rfc3339NanoTimestamp, SecretString,
    is_reauthorization_required,
};
use ring::signature::{self, KeyPair};
use serde_json::{Value, json};
use std::{collections::BTreeMap, sync::Arc, time::Duration};

const PRIVATE_KEY: &str = include_str!("fixtures/inert_test_rsa_pkcs8.txt");
fn verify_assertion(signed: &str, expected: &Value) {
    let parts: Vec<_> = signed.split('.').collect();
    assert_eq!(parts.len(), 3);
    let json_part =
        |s: &str| serde_json::from_slice::<Value>(&URL_SAFE_NO_PAD.decode(s).unwrap()).unwrap();
    assert_eq!(json_part(parts[0])["alg"], "RS256");
    let claims = json_part(parts[1]);
    for (claim, field) in [
        ("iss", "issuer"),
        ("sub", "subject"),
        ("aud", "audience"),
        ("scope", "scope"),
    ] {
        assert_eq!(claims[claim], expected[field]);
    }
    assert_eq!(
        claims["exp"].as_i64().unwrap() - claims["iat"].as_i64().unwrap(),
        expected["lifetimeSeconds"]
    );
    let body = PRIVATE_KEY
        .lines()
        .filter(|s| !s.starts_with('-'))
        .collect::<String>();
    let key = ring::rsa::KeyPair::from_pkcs8(&STANDARD.decode(body).unwrap()).unwrap();
    signature::UnparsedPublicKey::new(
        &signature::RSA_PKCS1_2048_8192_SHA256,
        key.public_key().as_ref(),
    )
    .verify(
        signed.rsplit_once('.').unwrap().0.as_bytes(),
        &URL_SAFE_NO_PAD.decode(parts[2]).unwrap(),
    )
    .unwrap();
}
struct Exchange(Value);
impl ProviderHttpTransport for Exchange {
    fn send(
        &self,
        request: &ProviderHttpRequest,
        timeout: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        let scenario = &self.0;
        assert_eq!(request.method, "POST");
        assert_eq!(request.url, scenario["endpoint"]);
        if let Some(nanos) = scenario["tokenExchangeTimeoutNanoseconds"].as_u64() {
            assert_eq!(timeout, Duration::from_nanos(nanos));
        }
        let mut params: BTreeMap<_, _> = form_urlencoded::parse(&request.body).collect();
        if !scenario["assertion"].is_null() {
            verify_assertion(&params.remove("assertion").unwrap(), &scenario["assertion"]);
        }
        assert_eq!(json!(params), scenario["parameters"]);
        assert!(
            !request
                .headers
                .iter()
                .any(|(name, _)| name.eq_ignore_ascii_case("Authorization"))
        );
        Ok(ProviderHttpResponse::new(
            200,
            ResponseHeaders::new(vec![]),
            Box::new(std::io::Cursor::new(
                scenario["response"].to_string().into_bytes(),
            )),
        ))
    }
}
#[test]
fn replay_manifest_grants() {
    let scenarios: Vec<Value> =
        serde_json::from_str(include_str!("fixtures/refresh-agreement-cases.json")).unwrap();
    assert!(!scenarios.is_empty());
    for scenario in scenarios {
        let now = Rfc3339NanoTimestamp::from_wire("2026-01-01T00:00:00Z").unwrap();
        let fixed_now = now.clone();
        let driver = ManifestCredentialRefreshDriver::new_with_clock(
            "Google Calendar",
            &serde_json::from_str(include_str!("../src/generated_refresh_authorization.json"))
                .unwrap(),
            ProviderHttpClient::with_transport(
                Arc::new(Exchange(scenario.clone())),
                Duration::from_secs(25),
            )
            .unwrap(),
            BTreeMap::new(),
            Box::new(move || fixed_now.clone()),
        )
        .unwrap();
        let fields = &scenario["credentials"];
        let mut credentials = Credentials {
            auth_method: scenario["methodId"].as_str().unwrap().into(),
            ..Default::default()
        };
        for (name, value) in fields.as_object().unwrap() {
            credentials = credentials.with_credential_value(name, value.as_str().unwrap().into());
        }
        if let Some(members) = scenario["keyMembers"].as_object() {
            let mut members = members.clone();
            members.insert("private_key".into(), PRIVATE_KEY.into());
            credentials.service_account_key = SecretString::new(json!(members).to_string());
        }
        for decision in scenario["refreshRequiredCases"].as_array().unwrap() {
            let mut prior = credentials.clone();
            if let Some(changes) = decision["credentials"].as_object() {
                for (name, value) in changes {
                    prior = prior.with_credential_value(name, value.as_str().unwrap().to_owned());
                }
            }
            let expires_at = match decision["expiresAt"].as_str().unwrap() {
                "fresh" => Some(Rfc3339NanoTimestamp::from_wire("2026-01-01T01:00:00Z").unwrap()),
                "expired" => Some(Rfc3339NanoTimestamp::from_wire("2025-12-31T23:59:59Z").unwrap()),
                "missing" => None,
                _ => panic!("unknown expiry"),
            };
            assert_eq!(
                driver.is_refresh_required(&CredentialRefreshState {
                    credentials: &prior,
                    expires_at,
                    now: now.clone()
                }),
                decision["expected"]
            );
        }
        let result = driver.refresh(&CredentialRefreshState {
            credentials: &credentials,
            expires_at: None,
            now: now.clone(),
        });
        match scenario.get("expectedError").and_then(Value::as_str) {
            None => {
                let result = result.unwrap();
                assert_eq!(result.credentials.auth_method, credentials.auth_method);
                for name in Credentials::credential_field_names() {
                    assert_eq!(
                        result.credentials.credential_value(name),
                        scenario["updates"]
                            .get(name)
                            .and_then(Value::as_str)
                            .unwrap_or(&credentials.credential_value(name))
                    );
                }
                assert_eq!(
                    result.expires_at.unix_nanoseconds() - now.unix_nanoseconds(),
                    i128::from(scenario["response"]["expires_in"].as_i64().unwrap())
                        * 1_000_000_000
                );
            }
            Some(kind @ ("reauthorization" | "retryable")) => assert_eq!(
                is_reauthorization_required(&*result.unwrap_err()),
                kind == "reauthorization"
            ),
            _ => panic!("unknown refresh classification"),
        }
    }
}
