// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_cohere::Client;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("cohere", "https://fixture.cohere.com", |scenario| {
        let token = if scenario.name.ends_with("-invalidKey") {
            "invalid\nkey"
        } else {
            "test-secret-key"
        };
        let limit = if scenario.name.ends_with("-smallLimit") {
            16
        } else {
            4194304
        };
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            SecretString::new(token),
        )]));
        let client = Arc::new(
            Client::with_http_client(
                "https://fixture.cohere.com",
                limit,
                Arc::new(credentials),
                scenario.http.clone(),
            )
            .unwrap(),
        );
        match scenario.operation_id {
            "chat" => scenario.check(client.chat()),
            "embed" => scenario.check(client.embed()),
            "rerank" => scenario.check(client.rerank()),
            operation => panic!("Unexpected operation {operation}"),
        }
    });
}
