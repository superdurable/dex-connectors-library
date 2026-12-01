// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_atlassian_trello::{Client, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;
#[path = "support/mutation_attempts.rs"]
mod mutation_attempts;

#[test]
fn replay_go_operations() {
    let endpoint = "https://api.trello.com/1";
    http_query_operations::replay("trello", endpoint, |scenario| {
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            Credentials {
                api_key: SecretString::new("0123456789abcdef0123456789abcdef"),
                token: SecretString::new("ATTAtrelloTestToken0123456789abcdef"),
            },
        )]));
        let client = Arc::new(
            Client::with_http_client(endpoint, 0, Arc::new(credentials), scenario.http.clone())
                .unwrap(),
        );
        match scenario.operation_id {
            "getCard" => scenario.check(client.get_card()),
            "listCards" => scenario.check(client.list_cards()),
            "createCard" => check_mutation(&scenario, client.create_card()),
            "addComment" => check_mutation(&scenario, client.add_comment()),
            "updateCard" => check_mutation(&scenario, client.update_card()),
            operation => panic!("Unexpected operation {operation} in {}", scenario.name),
        }
    });
}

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
