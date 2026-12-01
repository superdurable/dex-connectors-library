// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_notion::{Client, Config, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc, time::SystemTime};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[path = "support/mutation_attempts.rs"]
mod mutation_attempts;

#[test]
fn replay_go_notion_operations() {
    let count = std::cell::Cell::new(0);
    http_query_operations::replay("notion", "https://api.notion.com/v1", |scenario| {
        if !matches!(
            scenario.operation_id,
            "search" | "queryDatabase" | "getPage" | "createPage" | "updatePageProperties"
        ) {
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
            "queryDatabase" => scenario.check(client.query_database()),
            "getPage" => scenario.check(client.get_page()),
            "createPage" => mutation_attempts::replay(
                client.create_page(),
                &scenario.call,
                scenario.document,
                || scenario.request_counts(),
                http_query_operations::same_json_value,
            ),
            "updatePageProperties" => mutation_attempts::replay(
                client.update_page_properties(),
                &scenario.call,
                scenario.document,
                || scenario.request_counts(),
                http_query_operations::same_json_value,
            ),
            _ => unreachable!("unknown Notion operation {}", scenario.name),
        }
        count.set(count.get() + 1);
    });
    assert!(count.into_inner() >= 95);
}
