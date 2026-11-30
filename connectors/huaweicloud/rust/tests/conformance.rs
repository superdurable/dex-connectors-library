// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_huaweicloud::{Client, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[allow(dead_code)]
#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("huaweicloud", "https://iam.myhuaweicloud.com", |scenario| {
        assert_eq!(scenario.operation_id, "listAccessibleProjects");
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            Credentials {
                account_name: SecretString::new(match scenario.name {
                    "listAccessibleProjects-defect" => String::new(),
                    "listAccessibleProjects-wide-credential" => "界".repeat(171),
                    _ => "example-account".to_owned(),
                }),
                iam_username: SecretString::new("example-user"),
                iam_password: SecretString::new("synthetic-test-password"),
            },
        )])));
        let limit = if scenario.name.ends_with("-oversizedAuth") {
            16
        } else {
            1 << 20
        };
        let client =
            Arc::new(Client::with_http_client(credentials, scenario.http.clone(), limit).unwrap());
        scenario.check(client.list_accessible_projects());
    });
}
