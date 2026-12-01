// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_microsoft_outlook_mail::{Client, Config, Credentials};
use dex_connectors_sdk::{
    SecretString, StaticCredentialProvider, providerhttp::ProviderHttpRequest,
};
use serde_json::{Value, json};
use std::{collections::HashMap, sync::Arc};

#[allow(dead_code)]
#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[path = "support/mutation_attempts.rs"]
mod mutation_attempts;

#[test]
fn replay_go_operation_recordings() {
    let exercised = std::cell::Cell::new(0);
    http_query_operations::replay_with_content_check(
        "outlook-mail",
        "https://graph.microsoft.com/v1.0",
        check_content,
        |scenario| {
            let credentials = Credentials {
                auth_method: "microsoft-oauth".into(),
                access_token: SecretString::new("OUTLOOK_CONFORMANCE_TOKEN"),
                refresh_token: SecretString::new(""),
                client_id: String::new(),
                client_secret: SecretString::new(""),
                tenant_id: String::new(),
            };
            let provider = StaticCredentialProvider::new(HashMap::from([(
                scenario.connection.clone(),
                credentials,
            )]));
            let client = Arc::new(
                Client::with_http_clients(
                    Config::default(),
                    Arc::new(provider),
                    scenario.http.clone(),
                    scenario.http.clone(),
                    None,
                )
                .unwrap(),
            );
            match scenario.operation_id {
                "searchMessages" => {
                    scenario.check(client.search_messages());
                    exercised.set(exercised.get() + 1);
                }
                "getMessage" => {
                    scenario.check(client.get_message());
                    exercised.set(exercised.get() + 1);
                }
                "moveMessage" => {
                    mutation_attempts::replay(
                        client.move_message(),
                        &scenario.call,
                        scenario.document,
                        || scenario.request_counts(),
                        http_query_operations::same_json_value,
                    );
                    exercised.set(exercised.get() + 1);
                }
                "setMessageFlags" => {
                    mutation_attempts::replay(
                        client.set_message_flags(),
                        &scenario.call,
                        scenario.document,
                        || scenario.request_counts(),
                        http_query_operations::same_json_value,
                    );
                    exercised.set(exercised.get() + 1);
                }
                "sendMessage" => {
                    mutation_attempts::replay(
                        client.send_message(),
                        &scenario.call,
                        scenario.document,
                        || scenario.request_counts(),
                        http_query_operations::same_json_value,
                    );
                    exercised.set(exercised.get() + 1);
                }
                "replyToMessage" => {
                    mutation_attempts::replay(
                        client.reply_to_message(),
                        &scenario.call,
                        scenario.document,
                        || scenario.request_counts(),
                        http_query_operations::same_json_value,
                    );
                    exercised.set(exercised.get() + 1);
                }
                operation => panic!(
                    "Unexpected Outlook Mail operation {operation} in {}",
                    scenario.name
                ),
            }
        },
    );
    assert!(exercised.get() > 0);
}

fn check_content(request: &ProviderHttpRequest, exchange: &Value, scenario: &str) {
    let mut individual_headers = exchange.clone();
    let preferences = exchange["requestHeaders"]["Prefer"].as_array().unwrap();
    let combined = preferences
        .iter()
        .map(|value| value.as_str().unwrap())
        .collect::<Vec<_>>()
        .join(", ");
    individual_headers["requestHeaders"]["Prefer"] = json!([combined]);
    http_query_operations::check_request_content(request, &individual_headers, scenario);
}
