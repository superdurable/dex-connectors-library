// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use base64::{Engine, engine::general_purpose::URL_SAFE_NO_PAD};
use dex_connector_snowflake::{Client, Config, Credentials};
use dex_connectors_sdk::providerhttp::ProviderHttpRequest;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use serde_json::Value;
use std::{collections::HashMap, sync::Arc};

// Snowflake checks the actual JWT before comparing the recorded headers.
#[allow(dead_code)]
#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[path = "support/mutation_attempts.rs"]
mod mutation_attempts;

fn check_mutation<M: dex_connectors_sdk::Mutation>(
    scenario: &http_query_operations::Scenario<'_>,
    operation: M,
) where
    M::Input: serde::de::DeserializeOwned,
{
    mutation_attempts::replay(
        operation,
        &scenario.call,
        scenario.document,
        || scenario.request_counts(),
        http_query_operations::same_json_value,
    );
}

#[test]
fn replay_go_recordings() {
    http_query_operations::replay_with_content_check(
        "snowflake",
        "https://myorg-analytics.snowflakecomputing.com",
        check_content,
        |scenario| {
            let credential = if scenario.name == "submit-key-pair-jwt" {
                Credentials::key_pair(
                    "dex_service".into(),
                    SecretString::new(include_str!("support/inert_test_rsa_pkcs8.pem")),
                )
            } else {
                Credentials::programmatic_access_token(SecretString::new(
                    "pat-secret-value-0123456789",
                ))
            };
            let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
                scenario.connection.clone(),
                credential,
            )])));
            let client = Arc::new(
                Client::with_http_client(
                    Config {
                        account_identifier: "myorg-analytics".into(),
                        warehouse: "REPORTING_WH".into(),
                        role: "DEX_REPORTING".into(),
                        database: "ANALYTICS".into(),
                        schema: "BILLING".into(),
                        max_rows: 1,
                        ..Config::default()
                    },
                    credentials,
                    scenario.http.clone(),
                )
                .unwrap(),
            );
            match scenario.operation_id {
                "submitStatement" => check_mutation(&scenario, client.submit_statement()),
                "cancelStatement" => check_mutation(&scenario, client.cancel_statement()),
                "getStatementResult" => scenario.check(client.get_statement_result()),
                _ => panic!("unknown Snowflake operation"),
            }
        },
    );
}

fn check_content(request: &ProviderHttpRequest, exchange: &Value, scenario: &str) {
    if scenario != "submit-key-pair-jwt" {
        return http_query_operations::check_request_content(request, exchange, scenario);
    }
    let mut request = request.clone();
    let bearer = request
        .headers
        .iter_mut()
        .find(|(name, _)| name == "Authorization")
        .map(|(_, value)| value)
        .expect("authorization header");
    let (message, encoded_signature) = bearer
        .strip_prefix("Bearer ")
        .unwrap()
        .rsplit_once('.')
        .unwrap();
    let material = include_str!("support/inert_test_rsa_pkcs8.pem");
    let key = ring::rsa::KeyPair::from_pkcs8(pem::parse(material).unwrap().contents()).unwrap();
    ring::signature::UnparsedPublicKey::new(
        &ring::signature::RSA_PKCS1_2048_8192_SHA256,
        key.public().as_ref(),
    )
    .verify(
        message.as_bytes(),
        &URL_SAFE_NO_PAD.decode(encoded_signature).unwrap(),
    )
    .expect("valid Snowflake JWT");
    let (header, claims) = message.split_once('.').unwrap();
    assert_eq!(
        serde_json::from_slice::<Value>(&URL_SAFE_NO_PAD.decode(header).unwrap()).unwrap()["alg"],
        "RS256"
    );
    let claims: Value = serde_json::from_slice(&URL_SAFE_NO_PAD.decode(claims).unwrap()).unwrap();
    assert_eq!(claims["sub"], "MYORG-ANALYTICS.DEX_SERVICE");
    assert_eq!(
        claims["iss"],
        "MYORG-ANALYTICS.DEX_SERVICE.SHA256:MTlv+wS7x6v55ykGReowyCYbXwXz1doIu+fPQV7bxpw="
    );
    *bearer = "Bearer conformance-key-pair-jwt".into();
    http_query_operations::check_request_content(&request, exchange, scenario);
}
