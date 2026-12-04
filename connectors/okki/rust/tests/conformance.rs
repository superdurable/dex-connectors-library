// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_okki::{Client, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("okki", "https://api-sandbox.xiaoman.cn", |scenario| {
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            Credentials::new(
                "client123".into(),
                SecretString::new("secretKey"),
                SecretString::new(if scenario.name == "listCustomerFields-defect" {
                    ""
                } else {
                    "jwt123"
                }),
            ),
        )]));
        let client = Arc::new(
            Client::with_http_client(
                "https://api-sandbox.xiaoman.cn",
                if scenario.name.starts_with("listCustomerFields-oversized") {
                    16
                } else {
                    1 << 20
                },
                Arc::new(credentials),
                scenario.http.clone(),
            )
            .unwrap(),
        );
        match scenario.operation_id {
            "listCustomerFields" => scenario.check(client.list_customer_fields()),
            operation => panic!("Unexpected operation {operation} in {}", scenario.name),
        }
    });
}
