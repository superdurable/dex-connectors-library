// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_plaid::{Client, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;
#[path = "support/mutation_attempts.rs"]
mod mutation_attempts;

#[test]
fn replay_go_item_operations() {
    const ORIGIN: &str = "https://sandbox.plaid.com";
    http_query_operations::replay("plaid", ORIGIN, |scenario| {
        let mut credentials = HashMap::new();
        if !scenario.name.ends_with("-missing-credentials") {
            credentials.insert(
                scenario.connection.clone(),
                Credentials {
                    client_id: SecretString::new("sample-plaid-client-id"),
                    secret: SecretString::new("sample-plaid-secret"),
                    access_token: SecretString::new("sample-plaid-access-token"),
                },
            );
        }
        let limit = if scenario.name.ends_with("-over-limit") {
            12
        } else {
            1048576
        };
        let client = Arc::new(
            Client::with_http_client(
                Arc::new(StaticCredentialProvider::new(credentials)),
                scenario.http.clone(),
                limit,
                ORIGIN,
            )
            .unwrap(),
        );
        match scenario.operation_id {
            "getAccounts" => scenario.check(client.get_accounts()),
            "getItem" => scenario.check(client.get_item()),
            "removeItem" => mutation_attempts::replay(
                client.remove_item(),
                &scenario.call,
                scenario.document,
                || scenario.request_counts(),
                http_query_operations::same_json_value,
            ),
            other => panic!("unrecognized Plaid operation {other}"),
        }
    });
}
