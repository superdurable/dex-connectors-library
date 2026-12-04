// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_ucloud::{Client, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[allow(dead_code)]
#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("ucloud", "https://api.ucloud.cn", |scenario| {
        assert_eq!(scenario.operation_id, "getRegion");
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            Credentials {
                public_key: SecretString::new(if scenario.name == "getRegion-defect" {
                    ""
                } else {
                    "test-public-key"
                }),
                private_key: SecretString::new("test-private-key"),
            },
        )])));
        let client = Arc::new(
            Client::with_http_client(
                credentials,
                scenario.http.clone(),
                if scenario.name == "getRegion-oversized" {
                    16
                } else {
                    262144
                },
            )
            .unwrap(),
        );
        scenario.check(client.get_region());
    });
}
