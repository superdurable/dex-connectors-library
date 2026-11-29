// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_asana::Client;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("asana", "https://app.asana.com/api/1.0", |scenario| {
        let token = "asana-access-token";
        let limit = 4194304;
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            SecretString::new(token),
        )]));
        let client = Arc::new(
            Client::with_http_client(
                "https://app.asana.com/api/1.0",
                limit,
                Arc::new(credentials),
                scenario.http.clone(),
            )
            .unwrap(),
        );
        match scenario.operation_id {
            "getTask" => scenario.check(client.get_task()),
            "listTasks" => scenario.check(client.list_tasks()),
            "updateTask" => scenario.check_repeatable_write(client.update_task()),
            "createTask" | "addComment" => (),
            operation => panic!("Unexpected operation {operation} in {}", scenario.name),
        }
    });
}
