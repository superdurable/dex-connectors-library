// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_google_gemini::{Client, Config};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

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
    let manifest: serde_json::Value =
        serde_json::from_str(include_str!("../dex-connector.json")).unwrap();
    let declared: std::collections::BTreeSet<_> = manifest["factories"]
        .as_array()
        .unwrap()
        .iter()
        .filter(|factory| factory["kind"] != "trigger")
        .map(|f| f["operationId"].as_str().unwrap())
        .collect();
    let observed = std::cell::RefCell::new(std::collections::BTreeSet::new());
    http_query_operations::replay(
        "gemini",
        "https://generativelanguage.googleapis.com",
        |scenario| {
            if !declared.contains(scenario.operation_id) {
                return;
            }
            observed
                .borrow_mut()
                .insert(scenario.operation_id.to_string());
            let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
                scenario.connection.clone(),
                dex_connector_google_gemini::Credentials {
                    api_key: SecretString::new("AIzaSENTINEL-test-key_0123456789"),
                },
            )])));
            let client = Arc::new(
                Client::with_http_client(Config::default(), credentials, scenario.http.clone())
                    .unwrap(),
            );
            match scenario.operation_id {
                "listFileSearchStores" => scenario.check(client.list_file_search_stores()),
                "getFileSearchStore" => scenario.check(client.get_file_search_store()),
                "createFileSearchStore" => {
                    check_mutation(&scenario, client.create_file_search_store())
                }
                "deleteFileSearchStore" => {
                    check_mutation(&scenario, client.delete_file_search_store())
                }
                _ => panic!("Missing Rust replay for {}", scenario.name),
            }
        },
    );
    assert_eq!(
        observed.into_inner(),
        declared.into_iter().map(str::to_owned).collect()
    );
}
