// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_douyin::{Client, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc, time::SystemTime};
#[path = "support/http_query_operations.rs"]
mod http_query_operations;
#[test]
fn replay_go_recordings() {
    http_query_operations::replay("douyin", "https://open.douyin.com", |scenario| {
        assert_eq!(scenario.operation_id, "getBehaviorSummary");
        let credential = Credentials {
            client_key: "tt-test-app".into(),
            client_secret: SecretString::new(if scenario.name.ends_with("missing-secret") {
                ""
            } else {
                "test-client-secret"
            }),
        };
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            credential,
        )]));
        let time = if scenario.name.ends_with("before-ten") {
            "01:59:59"
        } else if scenario.name.ends_with("at-ten") {
            "02:00:00"
        } else {
            "04:00:00"
        };
        let now: SystemTime = format!("2026-11-16T{time}Z")
            .parse::<chrono::DateTime<chrono::Utc>>()
            .unwrap()
            .into();
        let client = Arc::new(
            Client::with_http_client(
                Arc::new(move || now),
                if scenario.name.ends_with("token-oversize") {
                    8
                } else {
                    1048576
                },
                Arc::new(credentials),
                scenario.http.clone(),
            )
            .unwrap(),
        );
        scenario.check(client.get_behavior_summary());
    });
}
