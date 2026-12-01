// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_linkedin::{Client, Config, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};
#[path = "support/http_query_operations.rs"]
mod http_query_operations;
#[test]
fn replay_query_requests() {
    http_query_operations::replay("linkedin", "https://api.linkedin.com", |scenario| {
        assert_eq!(scenario.operation_id, "getAuthenticatedProfile");
        let mut values = HashMap::new();
        if scenario.name != "missing-credential" {
            values.insert(
                scenario.connection.clone(),
                Credentials {
                    client_id: String::new(),
                    client_secret: SecretString::new(""),
                    access_token: SecretString::new("one-use-token"),
                    refresh_token: SecretString::new(""),
                },
            );
        }
        let client = Arc::new(
            Client::with_http_client(
                Config::default(),
                Arc::new(StaticCredentialProvider::new(values)),
                scenario.http.clone(),
            )
            .unwrap(),
        );
        scenario.check(client.get_authenticated_profile());
    });
}
