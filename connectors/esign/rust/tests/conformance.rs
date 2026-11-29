// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_esign::{Client, Credentials, GetSignFlowStatusOperation};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("esign", "https://openapi.esign.cn", |scenario| {
        assert_eq!(scenario.operation_id, "getSignFlowStatus");
        let token = SecretString::new(if scenario.name.ends_with("-missing-secret") {
            ""
        } else {
            "test-secret"
        });
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            Credentials {
                app_id: "app-123".into(),
                app_secret: token,
            },
        )])));
        let limit = if scenario.name.ends_with("-oversize") {
            16
        } else {
            1 << 20
        };
        let client =
            Arc::new(Client::with_http_client(credentials, scenario.http.clone(), limit).unwrap());
        scenario.check(GetSignFlowStatusOperation::with_clock(client, || {
            std::time::UNIX_EPOCH + std::time::Duration::from_millis(1794830400000)
        }));
    });
}
