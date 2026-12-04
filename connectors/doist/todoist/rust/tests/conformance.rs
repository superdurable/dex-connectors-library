// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_doist_todoist::Client;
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
        .map(|f| f["operationId"].as_str().unwrap())
        .collect();
    let observed = std::cell::RefCell::new(std::collections::BTreeSet::new());
    http_query_operations::replay("todoist", "https://api.todoist.com", |scenario| {
        if !declared.contains(scenario.operation_id) {
            return;
        }
        observed
            .borrow_mut()
            .insert(scenario.operation_id.to_string());
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            dex_connector_doist_todoist::Credentials {
                api_token: SecretString::new("todoist-test-token-never-persist"),
            },
        )])));
        let client = Arc::new(
            Client::with_http_client(
                "https://api.todoist.com/api/v1",
                1 << 20,
                credentials,
                scenario.http.clone(),
            )
            .unwrap(),
        );
        match scenario.operation_id {
            "getTask" => scenario.check(client.get_task()),
            "listTasks" => scenario.check(client.list_tasks()),
            "updateTaskContent" => check_mutation(&scenario, client.update_task_content()),
            "closeTask" => check_mutation(&scenario, client.close_task()),
            "reopenTask" => check_mutation(&scenario, client.reopen_task()),
            "createTask" => check_mutation(&scenario, client.create_task()),
            "deleteTask" => check_mutation(&scenario, client.delete_task()),
            _ => panic!("Missing Rust replay for {}", scenario.name),
        }
    });
    assert_eq!(
        observed.into_inner(),
        declared.into_iter().map(str::to_owned).collect()
    );
}
