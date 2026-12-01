// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_microsoft_todo::{Client, Config, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_queries() {
    http_query_operations::replay(
        "microsoft-todo",
        "https://graph.microsoft.com/v1.0",
        |scenario| {
            let access_token = if scenario.name == "listTaskLists-defect" {
                ""
            } else {
                "sample-access-token"
            };
            let provider = StaticCredentialProvider::new(HashMap::from([(
                scenario.connection.clone(),
                Credentials {
                    access_token: SecretString::new(access_token),
                    oauth_client_id: "sample-client-id".into(),
                    oauth_client_secret: SecretString::new("sample-client-secret"),
                    refresh_token: SecretString::new("sample-refresh-token"),
                },
            )]));
            let client = Arc::new(
                Client::with_http_clients(
                    Config::default(),
                    Arc::new(provider),
                    scenario.http.clone(),
                    scenario.http.clone(),
                )
                .unwrap(),
            );
            match scenario.operation_id {
                "listTaskLists" => scenario.check(client.list_task_lists()),
                "listTasks" => scenario.check(client.list_tasks()),
                "getTaskList" => scenario.check(client.get_task_list()),
                "getTask" => scenario.check(client.get_task()),
                "listLinkedResources" => scenario.check(client.list_linked_resources()),
                "getLinkedResource" => scenario.check(client.get_linked_resource()),
                operation => panic!("unknown Microsoft To Do operation {operation}"),
            }
        },
    );
}
