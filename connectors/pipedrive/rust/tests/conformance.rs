// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_pipedrive::{Client, Credentials};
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
    http_query_operations::replay("pipedrive", "https://api.pipedrive.com", |scenario| {
        if !operations.contains(scenario.operation_id) {
            return;
        }
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            Credentials::ApiToken(SecretString::new("pipedrive-unit-test-api-token")),
        )]));
        let client = Arc::new(
            Client::with_http_client(
                "https://api.pipedrive.com",
                1 << 20,
                Arc::new(credentials),
                scenario.http.clone(),
            )
            .unwrap(),
        );
        match scenario.operation_id {
            "getObject" => scenario.check(client.get_object()),
            "searchObjects" => scenario.check(client.search_objects()),
            "listObjects" => scenario.check(client.list_objects()),
            "updateObject" => mutation_attempts::replay(
                client.update_object(),
                &scenario.call,
                scenario.document,
                || scenario.request_counts(),
                http_query_operations::same_json_value,
            ),
            "createObject" => mutation_attempts::replay(
                client.create_object(),
                &scenario.call,
                scenario.document,
                || scenario.request_counts(),
                http_query_operations::same_json_value,
            ),
            "upsertObject" => mutation_attempts::replay(
                client.upsert_object(),
                &scenario.call,
                scenario.document,
                || scenario.request_counts(),
                http_query_operations::same_json_value,
            ),
            operation => panic!("Unexpected operation {operation} in {}", scenario.name),
        }
    });
}
