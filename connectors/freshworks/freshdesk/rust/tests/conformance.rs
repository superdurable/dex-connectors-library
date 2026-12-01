// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_freshworks_freshdesk::Client;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;
#[path = "support/mutation_attempts.rs"]
mod mutation_attempts;

#[test]
fn replay_go_recordings() {
    let manifest: serde_json::Value =
        serde_json::from_str(include_str!("../dex-connector.json")).unwrap();
    let operations: std::collections::HashSet<_> = manifest["factories"]
        .as_array()
        .unwrap()
        .iter()
        .map(|factory| factory["operationId"].as_str().unwrap())
        .collect();
    assert!(!operations.is_empty());
    let endpoint = "https://example.freshdesk.com/api/v2";
    http_query_operations::replay("freshdesk", endpoint, |scenario| {
        if !operations.contains(scenario.operation_id) {
            return;
        }
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            SecretString::new("freshdeskTestKey0123456789"),
        )]));
        let client = Arc::new(
            Client::with_http_client(endpoint, 0, Arc::new(credentials), scenario.http.clone())
                .unwrap(),
        );
        match scenario.operation_id {
            "getTicket" => scenario.check(client.get_ticket()),
            "searchTickets" => scenario.check(client.search_tickets()),
            "updateTicket" => check_mutation(&scenario, client.update_ticket()),
            "createTicket" => check_mutation(&scenario, client.create_ticket()),
            "addNote" => check_mutation(&scenario, client.add_note()),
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
