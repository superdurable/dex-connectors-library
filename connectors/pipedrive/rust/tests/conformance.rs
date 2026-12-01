// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_pipedrive::{Client, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("pipedrive", "https://api.pipedrive.com", |scenario| {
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
            operation => panic!("Unexpected operation {operation} in {}", scenario.name),
        }
    });
}
