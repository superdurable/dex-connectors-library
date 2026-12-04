// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_qiniu::{Client, Credentials, ListBucketsOperation};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[allow(dead_code)]
#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("qiniu", "http://127.0.0.1:12345", |scenario| {
        assert_eq!(scenario.operation_id, "listBuckets");
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            Credentials {
                access_key: SecretString::new("test-access-key"),
                secret_key: SecretString::new(if scenario.name == "listBuckets-defect" {
                    ""
                } else {
                    "test-secret-key"
                }),
            },
        )])));
        let client = Arc::new(
            Client::with_http_client(
                credentials,
                scenario.http.clone(),
                if scenario.name.contains("-oversized") {
                    16
                } else {
                    262144
                },
                if scenario.name.ends_with("-gateway") {
                    "http://127.0.0.1:12345/region/v1"
                } else {
                    "http://127.0.0.1:12345"
                },
            )
            .unwrap(),
        );
        let clock = std::time::UNIX_EPOCH + std::time::Duration::from_millis(1794616205000);
        scenario.check(ListBucketsOperation::with_clock(client, move || clock));
    });
}
