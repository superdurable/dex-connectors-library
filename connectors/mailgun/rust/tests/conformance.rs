// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_mailgun::Client;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
pub mod http_query_operations;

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
        "mailgun",
        "https://api.mailgun.net",
        check_request,
        |scenario| {
            let key = if scenario.name.ends_with("-missing-credentials") {
                ""
            } else {
                "test-key-123"
            };
            let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
                scenario.connection.clone(),
                SecretString::new(key),
            )])));
            let client = Arc::new(
                Client::with_http_client(
                    "https://api.mailgun.net",
                    if scenario.name == "sendMessage-oversized" {
                        16
                    } else {
                        1 << 20
                    },
                    credentials,
                    scenario.http.clone(),
                )
                .unwrap(),
            );
            match scenario.operation_id {
                "listDomains" => scenario.check(client.list_domains()),
                "getEvents" => scenario.check(client.get_events()),
                "sendMessage" => check_mutation(&scenario, client.send_message()),
                other => panic!("Unknown Mailgun operation {other}"),
            }
        },
    );
}
#[path = "support/multipart_form.rs"]
mod multipart_form;
fn check_request(
    request: &dex_connectors_sdk::providerhttp::ProviderHttpRequest,
    exchange: &serde_json::Value,
    scenario: &str,
) {
    if exchange.get("requestBody").is_none() {
        assert!(request.body.is_empty());
    }
    let mut headers = std::collections::BTreeMap::new();
    for (name, value) in &request.headers {
        let header = if name.eq_ignore_ascii_case("Content-Type") {
            multipart_form::assert_parts(
                value,
                &request.body,
                &exchange["requestBody"]["$multipart"],
            );
            "multipart/form-data"
        } else {
            value
        };
        headers.entry(name).or_insert_with(Vec::new).push(header);
    }
    assert_eq!(
        serde_json::to_value(headers).unwrap(),
        exchange["requestHeaders"],
        "{scenario}"
    );
}
