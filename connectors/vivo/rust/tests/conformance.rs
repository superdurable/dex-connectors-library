// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_vivo::{Client, Credentials, GetOnlineVersionOperation};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[allow(dead_code)]
#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("vivo", "https://developer-api.vivo.com.cn", |scenario| {
        assert_eq!(scenario.operation_id, "getOnlineVersion");
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            Credentials {
                account: SecretString::new("test-account"),
                secret: SecretString::new("test-secret"),
            },
        )])));
        let client = Arc::new(
            Client::with_http_client(credentials, scenario.http.clone(), 1 << 20).unwrap(),
        );
        let clock = std::time::UNIX_EPOCH + std::time::Duration::from_millis(1731510000000);
        scenario.check(GetOnlineVersionOperation::with_clock(client, move || clock));
    });
}
