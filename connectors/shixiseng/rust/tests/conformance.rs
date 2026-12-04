// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_shixiseng::Client;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("shixiseng", "https://open.shixiseng.com", |scenario| {
        assert_eq!(scenario.operation_id, "listIndustries");
        let keys = dex_connector_shixiseng::Credentials {
            app_id: SecretString::new("merchant-id"),
            app_secret: SecretString::new(if scenario.name == "listIndustries-defect" {
                ""
            } else {
                "merchant-secret"
            }),
        };
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            keys,
        )])));
        let limit = if scenario.name == "listIndustries-oversized" {
            16
        } else {
            1 << 20
        };
        let client = Arc::new(
            Client::with_http_client(
                Arc::new(|| std::time::UNIX_EPOCH + std::time::Duration::from_secs(1731510000)),
                credentials,
                scenario.http.clone(),
                limit,
            )
            .unwrap(),
        );
        scenario.check(client.list_industries());
    });
}
