// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_feihan::{Client, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[allow(dead_code)]
#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("feihan", "https://api2.ofpay.com", |scenario| {
        assert_eq!(scenario.operation_id, "queryRechargeOrder");
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            Credentials {
                project_id: "A12345".into(),
                password: SecretString::new(if scenario.name.ends_with("-missing-password") {
                    ""
                } else {
                    "project-password"
                }),
                key_str: SecretString::new("private-key"),
            },
        )])));
        let client = Arc::new(
            Client::with_http_client(
                "https://api2.ofpay.com",
                if scenario.name.ends_with("-oversize") {
                    16
                } else {
                    262144
                },
                credentials,
                scenario.http.clone(),
            )
            .unwrap(),
        );
        scenario.check(client.query_recharge_order());
    });
}
