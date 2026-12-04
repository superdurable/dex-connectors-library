// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_baishancloud::Client;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("baishancloud", "https://cdn.api.baishan.com", |scenario| {
        assert_eq!(scenario.operation_id, "describeDomain");
        let token = SecretString::new(match scenario.name {
            "describeDomain-bad-token" => "bad token",
            "describeDomain-reserved-token" => "x+&%/#",
            _ => "secretToken",
        });
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            token,
        )])));
        let client = Arc::new(
            Client::with_http_client(
                credentials,
                scenario.http.clone(),
                "https://cdn.api.baishan.com",
                if scenario.name.ends_with("-oversized") {
                    16
                } else {
                    1 << 20
                },
            )
            .unwrap(),
        );
        scenario.check(client.describe_domain());
    });
}
