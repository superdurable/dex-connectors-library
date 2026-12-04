// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_figma::Client;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("figma", "https://api.figma.com", |scenario| {
        let key = if scenario.name == "getFile-missing-token" {
            ""
        } else {
            "test-secret-key"
        };
        let limit = if scenario.name == "getFileComments-oversized" {
            16
        } else {
            8388608
        };
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            SecretString::new(key),
        )]));
        let client = Arc::new(
            Client::with_http_client(
                "https://api.figma.com/v1",
                limit,
                Arc::new(credentials),
                scenario.http.clone(),
            )
            .unwrap(),
        );
        match scenario.operation_id {
            "getFile" => scenario.check(client.get_file()),
            "getFileComments" => scenario.check(client.get_file_comments()),
            "getFileNodes" => scenario.check(client.get_file_nodes()),
            operation => panic!("Unexpected operation {operation}"),
        }
    });
}
