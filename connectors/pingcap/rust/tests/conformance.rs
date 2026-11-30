// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_pingcap::{Client, Credentials, ListProjectsOperation};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};
#[path = "support/http_query_operations.rs"]
mod http_query_operations;
#[test]
fn replay_catalog_pages() {
    const ORIGIN: &str = "https://api.tidbcloud.com";
    http_query_operations::replay("pingcap", ORIGIN, |scenario| {
        let origin = ORIGIN;
        assert_eq!(scenario.operation_id, "listProjects");
        let credentials = Credentials {
            public_key: SecretString::new("test-public-key"),
            private_key: SecretString::new("test-private-key"),
        };
        let client = Arc::new(
            Client::with_http_client(
                Arc::new(StaticCredentialProvider::new(HashMap::from([(
                    scenario.connection.clone(),
                    credentials,
                )]))),
                scenario.http.clone(),
                if scenario.name.ends_with("-oversized") {
                    16
                } else {
                    262144
                },
                origin,
            )
            .unwrap(),
        );
        use sha2::{Digest, Sha256};
        let mut hash = Sha256::new();
        hash.update(scenario.document["randomSeed"].as_str().unwrap_or(""));
        hash.update([0u8; 8]);
        let block = hash.finalize();
        let index = std::sync::atomic::AtomicUsize::new(0);
        let clock = chrono::DateTime::parse_from_rfc3339(
            scenario.document["fixedClock"]
                .as_str()
                .unwrap_or("2026-11-12T10:00:00Z"),
        )
        .unwrap()
        .into();
        scenario.check(ListProjectsOperation::with_request_sources(
            client,
            move || clock,
            move || {
                let start = index.fetch_add(16, std::sync::atomic::Ordering::SeqCst);
                block
                    .get(start..start + 16)
                    .and_then(|slice| slice.try_into().ok())
            },
        ));
    });
}
