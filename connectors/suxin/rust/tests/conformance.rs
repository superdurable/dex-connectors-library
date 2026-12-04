// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_suxin::{Client, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[allow(dead_code)]
#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("suxin", "https://pc.suxin365.com", |scenario| {
        assert_eq!(scenario.operation_id, "listOrganizations");
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            Credentials {
                app_id: SecretString::new(if scenario.name == "listOrganizations-defect" {
                    ""
                } else {
                    "app_test_123"
                }),
                api_key: SecretString::new("sk_test_123"),
            },
        )])));
        let client = Arc::new(
            Client::with_http_client(credentials, scenario.http.clone(), 1 << 20).unwrap(),
        );
        scenario.check(client.list_organizations());
    });
}
