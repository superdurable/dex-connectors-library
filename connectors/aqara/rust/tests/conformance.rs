// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_aqara::{Credentials, ListDevicesOperation};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("aqara", "http://127.0.0.1:12345", |scenario| {
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            Credentials {
                app_id: "app-id".into(),
                key_id: "key-id".into(),
                app_key: SecretString::new("app-key"),
                access_token: SecretString::new("access-token"),
            },
        )]));
        let operation = ListDevicesOperation::with_signing_sources(
            "http://127.0.0.1:12345",
            Arc::new(credentials),
            scenario.http.clone(),
            if scenario.name == "listDevices-oversized" {
                4
            } else {
                1 << 20
            },
            Arc::new(|| {
                Some([
                    0x31, 0x56, 0x85, 0x32, 0x99, 0xf3, 0x13, 0xe2, 0x3d, 0xc1, 0x2e, 0x17, 0x03,
                    0xdc, 0x12, 0xe1,
                ])
            }),
            Arc::new(|| std::time::UNIX_EPOCH + std::time::Duration::from_millis(1698315752000)),
        )
        .unwrap();
        assert_eq!(scenario.operation_id, "listDevices");
        scenario.check(operation);
    });
}
