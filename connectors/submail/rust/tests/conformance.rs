// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_submail::Client;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("submail", "https://api-v4.mysubmail.com", |scenario| {
        assert_eq!(scenario.operation_id, "getSMSBalance");
        let (app_id, app_key) = match scenario.name {
            "getSMSBalance-defect" => ("", ""),
            "getSMSBalance-encoded-form" => ("app+20%", "test&key+中文="),
            _ => ("test-app-id", "test-app-key"),
        };
        let keys = dex_connector_submail::Credentials {
            app_id: app_id.to_owned(),
            app_key: SecretString::new(app_key),
        };
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            keys,
        )])));
        let limit = if scenario.name.starts_with("getSMSBalance-oversized") {
            16
        } else {
            4096
        };
        let client = Arc::new(
            Client::with_http_client(
                "https://api-v4.mysubmail.com",
                credentials,
                scenario.http.clone(),
                limit,
            )
            .unwrap(),
        );
        scenario.check(client.get_sms_balance());
    });
}
