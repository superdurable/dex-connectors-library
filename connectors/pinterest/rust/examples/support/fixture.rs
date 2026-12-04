// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_pinterest::{Client, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[allow(dead_code)]
#[path = "../../tests/support/http_query_operations.rs"]
mod recordings;

pub fn verify(name: &str, run: impl Fn(Arc<Client>, &serde_json::Value) -> serde_json::Value) {
    let matched = std::cell::Cell::new(false);
    recordings::replay("pinterest", "https://api.pinterest.com", |scenario| {
        if scenario.name != name {
            return;
        }
        assert!(!matched.replace(true), "duplicate scenario name");
        let credentials = Credentials {
            client_id: "fixture-client".into(),
            client_secret: SecretString::new("fixture-secret"),
            access_token: SecretString::new("test-pinterest-token"),
            refresh_token: SecretString::new("fixture-refresh"),
        };
        let client = Client::with_http_client(
            "https://api.pinterest.com",
            2 << 20,
            Arc::new(StaticCredentialProvider::new(HashMap::from([(
                scenario.connection.clone(),
                credentials,
            )]))),
            scenario.http.clone(),
        )
        .unwrap();
        let actual = run(Arc::new(client), &scenario.document["input"]);
        assert_eq!(actual, scenario.document["expected"]["output"]);
        let count = scenario.document["exchanges"].as_array().unwrap().len();
        assert_eq!(scenario.request_counts(), (count, count));
    });
    assert!(matched.get(), "missing Go example scenario {name}");
}
