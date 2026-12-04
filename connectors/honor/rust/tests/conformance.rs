// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_honor::{Client, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[allow(dead_code)]
#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay_at_origins(
        "honor",
        |path| {
            if path == "/auth/token" {
                "https://iam.developer.honor.com"
            } else {
                "https://appmarket-openapi-drcn.cloud.honor.com"
            }
        },
        http_query_operations::check_request_content,
        |scenario| {
            assert_eq!(scenario.operation_id, "lookupAppID");
            let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
                scenario.connection.clone(),
                Credentials {
                    client_id: SecretString::new("test-client"),
                    client_secret: SecretString::new("test-secret"),
                },
            )])));
            let client = Arc::new(
                Client::with_http_client(credentials, scenario.http.clone(), 1 << 20).unwrap(),
            );
            scenario.check(client.lookup_app_id());
        },
    );
}
