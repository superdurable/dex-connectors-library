// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_easemob::{Credentials, GetUserDetailOperation};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("easemob", "http://127.0.0.1:12345", |scenario| {
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            Credentials {
                app_key: if scenario.name == "getUserDetail-missing-credentials" {
                    String::new()
                } else {
                    "demo#chat".into()
                },
                client_id: "client-id".into(),
                client_secret: SecretString::new("client-secret"),
            },
        )]));
        let operation = GetUserDetailOperation::with_http_client(
            "http://127.0.0.1:12345",
            Arc::new(credentials),
            scenario.http.clone(),
            if scenario.name == "getUserDetail-oversize-user" {
                120
            } else {
                65536
            },
        )
        .unwrap();
        assert_eq!(scenario.operation_id, "getUserDetail");
        scenario.check(operation);
    });
}
