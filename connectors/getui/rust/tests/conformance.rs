// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_getui::{Client, Credentials, GetDailyPushReportOperation};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("getui", "https://restapi.getui.com", |scenario| {
        assert_eq!(scenario.operation_id, "getDailyPushReport");
        let token = SecretString::new(if scenario.name.ends_with("-defect") {
            ""
        } else {
            "test-mastersecret"
        });
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            Credentials {
                app_id: "test-app".into(),
                app_key: SecretString::new("test-appkey"),
                master_secret: token,
            },
        )])));
        let limit = if scenario.name.ends_with("-oversized") {
            16
        } else {
            1 << 20
        };
        let clock =
            chrono::DateTime::parse_from_rfc3339(scenario.document["fixedClock"].as_str().unwrap())
                .unwrap()
                .into();
        let client =
            Arc::new(Client::with_http_client(credentials, scenario.http.clone(), limit).unwrap());
        scenario.check(GetDailyPushReportOperation::with_clock(client, move || {
            clock
        }));
    });
}
