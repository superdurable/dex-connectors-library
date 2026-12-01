// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_freshworks_freshdesk::Client;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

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
            operation => panic!("Unexpected operation {operation} in {}", scenario.name),
        }
    });
}
