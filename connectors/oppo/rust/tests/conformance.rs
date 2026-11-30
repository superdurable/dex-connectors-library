// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_oppo::{Client, Credentials, GetPushQuotaOperation};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[allow(dead_code)]
#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay_at_origins(
        "oppo",
        |path| match path {
            "/server/v1/auth" => "https://api.push.oppomobile.com",
            "/server/v1/feedback/fetch_push_permit" => "https://feedback.push.oppomobile.com",
            _ => panic!("unexpected provider path"),
        },
        http_query_operations::check_request_content,
        |scenario| {
            assert_eq!(scenario.operation_id, "getPushQuota");
            let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
                scenario.connection.clone(),
                Credentials {
                    app_key: SecretString::new("test-app-key"),
                    master_secret: SecretString::new(if scenario.name == "getPushQuota-defect" {
                        ""
                    } else {
                        "test-master-secret"
                    }),
                },
            )])));
            let client = Arc::new(
                Client::with_http_client(credentials, scenario.http.clone(), 1 << 20).unwrap(),
            );
            let clock = std::time::UNIX_EPOCH + std::time::Duration::from_millis(1731510000000);
            scenario.check(GetPushQuotaOperation::with_clock(client, move || clock));
        },
    );
}
