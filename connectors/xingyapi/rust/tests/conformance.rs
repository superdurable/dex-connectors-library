// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_xingyapi::Client;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("xingyapi", "https://api.xingyapi.com", |scenario| {
        assert_eq!(scenario.operation_id, "getInstanceOnlineStatus");
        let token = SecretString::new(if scenario.name.ends_with("-defect") {
            ""
        } else {
            "test-secret"
        });
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            token,
        )])));
        let limit = if scenario.name.ends_with("-oversized") {
            16
        } else {
            1 << 20
        };
        let client =
            Arc::new(Client::with_http_client(credentials, scenario.http.clone(), limit).unwrap());
        scenario.check(client.get_instance_online_status());
    });
}
