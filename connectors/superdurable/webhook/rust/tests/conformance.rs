// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

#[path = "support/http_query_operations.rs"]
pub mod http_query_operations;
#[path = "support/mutation_attempts.rs"]
mod mutation_attempts;
use dex_connector_superdurable_webhook::{Client, Config, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{
    collections::HashMap,
    sync::Arc,
    time::{Duration, UNIX_EPOCH},
};

#[test]
fn replay_go_recordings() {
    let count = std::cell::Cell::new(0);
    http_query_operations::replay("webhook", "https://receiver.example", |s| {
        assert_eq!(s.operation_id, "sendEvent");
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            s.connection.clone(),
            Credentials {
                signing_secret: SecretString::new("SENTINEL-SIGNING-SECRET"),
            },
        )]));
        let config = Config {
            delivery_url: if s.name == "defect-no-delivery-url" {
                String::new()
            } else {
                "https://receiver.example/events".into()
            },
            ..Default::default()
        };
        let client = Arc::new(
            Client::with_http_client(
                config,
                Arc::new(credentials),
                s.http.clone(),
                Arc::new(|| UNIX_EPOCH + Duration::from_secs(1790769600)),
            )
            .unwrap(),
        );
        mutation_attempts::replay(
            client.send_event(),
            &s.call,
            s.document,
            || s.request_counts(),
            http_query_operations::same_json_value,
        );
        count.set(count.get() + 1);
    });
    assert!(count.get() >= 8);
}
