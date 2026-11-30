// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_iflytek::{Config, CreateChatCompletionOperation};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("iflytek", "http://127.0.0.1:12345", |scenario| {
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            SecretString::new("spark-test-password"),
        )]));
        let query = CreateChatCompletionOperation::with_http_client(
            Config {
                base_url: "http://127.0.0.1:12345".into(),
                max_response_bytes: if scenario.name.contains("-oversized") {
                    16
                } else {
                    131072
                },
                ..Config::default()
            },
            Arc::new(credentials),
            scenario.http.clone(),
        )
        .unwrap();
        assert_eq!(scenario.operation_id, "createChatCompletion");
        scenario.check(query);
    });
}
