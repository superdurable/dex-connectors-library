// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_fxiaoke::{Credentials, ListObjectMetadataOperation};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("fxiaoke", "https://open.fxiaoke.com", |scenario| {
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            Credentials {
                app_id: if scenario.name.ends_with("-defect") {
                    String::new()
                } else {
                    "FSAID_123".into()
                },
                app_secret: SecretString::new("app-secret"),
                permanent_code: SecretString::new("permanent-code"),
            },
        )]));
        let ids: std::collections::VecDeque<_> = scenario.document["exchanges"]
            .as_array()
            .unwrap()
            .iter()
            .map(|e| {
                uuid::Uuid::parse_str(e["query"]["thirdTraceId"][0].as_str().unwrap()).unwrap()
            })
            .collect();
        let ids = std::sync::Mutex::new(ids);
        let operation = ListObjectMetadataOperation::with_http_client(
            dex_connector_fxiaoke::Config {
                employee_id: "employee-123".into(),
                max_response_bytes: if scenario.name.ends_with("-oversized") {
                    16
                } else {
                    1048576
                },
                ..Default::default()
            },
            Arc::new(credentials),
            scenario.http.clone(),
            Arc::new(move || ids.lock().unwrap().pop_front().unwrap()),
        )
        .unwrap();
        assert_eq!(scenario.operation_id, "listObjectMetadata");
        scenario.check(operation);
    });
}
