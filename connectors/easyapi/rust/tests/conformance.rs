// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_easyapi::Client;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("easyapi", "https://fapiao-api.easyapi.com", |scenario| {
        assert_eq!(scenario.operation_id, "queryShop");
        let keys = dex_connector_easyapi::Credentials {
            app_key: SecretString::new("test-key"),
            app_secret: SecretString::new(if scenario.name == "queryShop-missing-credentials" {
                ""
            } else {
                "private-secret"
            }),
        };
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            keys,
        )])));
        let limit = if scenario.name == "queryShop-oversize" {
            5
        } else {
            1 << 20
        };
        let client = Arc::new(
            Client::with_http_client(
                "https://fapiao-api.easyapi.com",
                credentials,
                scenario.http.clone(),
                limit,
            )
            .unwrap(),
        );
        scenario.check(client.query_shop());
    });
}
