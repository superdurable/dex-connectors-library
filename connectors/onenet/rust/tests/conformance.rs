// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_onenet::{Client, Config, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
pub mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("onenet", "https://iot-api.heclouds.com", |scenario| {
        let creds = Credentials {
            user_id: "130037".into(),
            access_key: SecretString::new("dGVzdC1hY2Nlc3Mta2V5"),
            product_id: "demo123".into(),
        };
        let provider = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            creds,
        )])));
        let config = Config {
            max_response_bytes: if scenario.name == "queryDeviceDetail-oversized" {
                5
            } else {
                65536
            },
            ..Default::default()
        };
        let client = Arc::new(
            Client::with_http_client(config, provider, scenario.http.clone(), || {
                std::time::UNIX_EPOCH + std::time::Duration::from_secs(1767225600)
            })
            .unwrap(),
        );
        assert_eq!(scenario.operation_id, "queryDeviceDetail");
        scenario.check(client.query_device_detail());
    });
}
