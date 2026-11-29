// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_shoplazza::{Client, Config};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};
#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("shoplazza", "https://sample.myshoplaza.com", |scenario| {
        assert_eq!(scenario.operation_id, "getShop");
        let key = if scenario.name == "getShop-defect" {
            ""
        } else {
            "test-shoplazza-token"
        };
        let limit = if scenario.name.contains("smallLimit") {
            16
        } else {
            262144
        };
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            SecretString::new(key),
        )]));
        let client = Arc::new(
            Client::with_http_client(
                "sample.myshoplaza.com",
                limit,
                Arc::new(credentials),
                scenario.http.clone(),
            )
            .unwrap(),
        );
        scenario.check(client.get_shop());
    });
}
#[test]
fn requires_the_store_system_hostname() {
    for domain in [
        "",
        "Store.myshoplaza.com",
        "a.b.myshoplaza.com",
        "-shop.myshoplaza.com",
        "store.example",
        "https://store.myshoplaza.com",
        "store.myshoplaza.com/",
    ] {
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::new()));
        assert!(
            Client::new(
                Config {
                    shop_domain: domain.into(),
                    ..Config::default()
                },
                credentials
            )
            .is_err()
        );
    }
}
