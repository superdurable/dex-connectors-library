// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_oceanbase::{Client, Credentials, ListInstancesOperation};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};
// The shared runner also supplies single-origin entry points.
#[allow(dead_code)]
#[path = "support/http_query_operations.rs"]
mod http_query_operations;
#[test]
fn replay_catalog_pages() {
    use std::sync::atomic::{AtomicBool, Ordering};
    let international = Arc::new(AtomicBool::new(false));
    let chosen = international.clone();
    let origin = |flag| {
        if flag {
            "https://api-cloud.oceanbase.com"
        } else {
            "https://api-cloud-cn.oceanbase.com"
        }
    };
    http_query_operations::replay_at_origins(
        "oceanbase",
        move |_| origin(chosen.load(Ordering::SeqCst)),
        http_query_operations::check_request_content,
        |scenario| {
            let other = scenario.name.contains("international");
            international.store(other, Ordering::SeqCst);
            let origin = origin(other);
            assert_eq!(scenario.operation_id, "listInstances");
            let credentials = Credentials {
                access_key_id: SecretString::new("REDACTED_OCEANBASE_ACCESS_KEY"),
                access_key_secret: SecretString::new("REDACTED_OCEANBASE_SECRET"),
                project_id: SecretString::new("REDACTED_PROJECT_ID"),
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
                        1048576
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
            scenario.check(ListInstancesOperation::with_request_sources(
                client,
                move || clock,
                move || {
                    let start = index.fetch_add(16, std::sync::atomic::Ordering::SeqCst);
                    block
                        .get(start..start + 16)
                        .and_then(|slice| slice.try_into().ok())
                },
            ));
        },
    );
}
