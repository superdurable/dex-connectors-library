// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_upyun::{Client, Credentials, GetServiceUsageOperation};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[allow(dead_code)]
#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("upyun", "https://v0.api.upyun.com", |scenario| {
        assert_eq!(scenario.operation_id, "getServiceUsage");
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            Credentials {
                operator: "upyun".into(),
                password: SecretString::new(if scenario.name == "getServiceUsage-defect" {
                    ""
                } else {
                    "password"
                }),
            },
        )])));
        let client = Arc::new(
            Client::with_http_client(
                credentials,
                scenario.http.clone(),
                if scenario.name.ends_with("-oversized") {
                    3
                } else {
                    1024
                },
                if scenario.name.ends_with("-gateway") {
                    "https://v0.api.upyun.com/region/v1"
                } else {
                    ""
                },
                "bucket",
            )
            .unwrap(),
        );
        let clock = std::time::UNIX_EPOCH + std::time::Duration::from_millis(1735787045000);
        scenario.check(GetServiceUsageOperation::with_clock(client, move || clock));
    });
}
