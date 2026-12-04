// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_microsoft_azure_devops::Client;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay(
        "azure-devops",
        "https://dev.azure.com/example",
        |scenario| {
            let key = if scenario.name == "listProjects-defect" {
                ""
            } else {
                "test-token"
            };
            let limit = 1048576;
            let credentials = StaticCredentialProvider::new(HashMap::from([(
                scenario.connection.clone(),
                SecretString::new(key),
            )]));
            let client = Arc::new(
                Client::with_http_client(
                    "https://dev.azure.com/example",
                    limit,
                    Arc::new(credentials),
                    scenario.http.clone(),
                )
                .unwrap(),
            );
            match scenario.operation_id {
                "getWorkItem" => scenario.check(client.get_work_item()),
                "listProjects" => scenario.check(client.list_projects()),
                "queryWorkItems" => scenario.check(client.query_work_items()),
                operation => panic!("Unexpected operation {operation}"),
            }
        },
    );
}
