// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_coda::Client;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("coda", "https://coda.io", |scenario| {
        let token = if scenario.name == "getDoc-missing-token" {
            ""
        } else {
            "test-token"
        };
        let limit = if scenario.name == "listColumns-oversized" {
            16
        } else {
            2097152
        };
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            SecretString::new(token),
        )]));
        let client = Arc::new(
            Client::with_http_client(
                "https://coda.io/apis/v1",
                limit,
                Arc::new(credentials),
                scenario.http.clone(),
            )
            .unwrap(),
        );
        match scenario.operation_id {
            "listDocs" => scenario.check(client.list_docs()),
            "getDoc" => scenario.check(client.get_doc()),
            "listTables" => scenario.check(client.list_tables()),
            "getTable" => scenario.check(client.get_table()),
            "listColumns" => scenario.check(client.list_columns()),
            "listRows" => scenario.check(client.list_rows()),
            "getRow" => scenario.check(client.get_row()),
            operation => panic!("Unexpected operation {operation}"),
        }
    });
}
