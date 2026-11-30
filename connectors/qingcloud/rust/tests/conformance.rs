// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_qingcloud::{Client, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[allow(dead_code)]
#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("qingcloud", "https://api.qingcloud.com", |scenario| {
        assert_eq!(scenario.operation_id, "describeZones");
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            Credentials {
                access_key_id: String::from(if scenario.name == "describeZones-defect" {
                    ""
                } else if scenario.name.ends_with("-punctuation-key") {
                    "demo*~+/=!"
                } else {
                    "REDACTED_QINGCLOUD_ACCESS_KEY"
                }),
                secret_access_key: SecretString::new("REDACTED_QINGCLOUD_SECRET"),
            },
        )])));
        let client = Arc::new(
            Client::with_http_client(
                credentials,
                scenario.http.clone(),
                if scenario.name.contains("-oversized-") {
                    16
                } else {
                    65536
                },
            )
            .unwrap(),
        );
        let instant =
            chrono::DateTime::parse_from_rfc3339(scenario.document["fixedClock"].as_str().unwrap())
                .unwrap();
        let clock = std::time::SystemTime::from(instant);
        scenario.check(dex_connector_qingcloud::DescribeZonesOperation::with_clock(
            client,
            move || clock,
        ));
    });
}
