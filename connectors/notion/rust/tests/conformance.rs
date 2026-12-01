// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_notion::{Client, Config, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc, time::SystemTime};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_page_reads_and_search() {
    let count = std::cell::Cell::new(0);
    http_query_operations::replay("notion", "https://api.notion.com/v1", |scenario| {
        if !matches!(scenario.operation_id, "search" | "getPage") {
            return;
        }
        let provider = StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            Credentials {
                api_token: SecretString::new("ntn_test_token_value"),
            },
        )]));
        let client = Arc::new(
            Client::with_http_client(
                Config::default(),
                Arc::new(provider),
                scenario.http.clone(),
                SystemTime::now,
            )
            .unwrap(),
        );
        match scenario.operation_id {
            "search" => scenario.check(client.search()),
            "getPage" => scenario.check(client.get_page()),
            _ => unreachable!("unknown Notion read {}", scenario.name),
        }
        count.set(count.get() + 1);
    });
    assert!(count.into_inner() >= 32);
}
