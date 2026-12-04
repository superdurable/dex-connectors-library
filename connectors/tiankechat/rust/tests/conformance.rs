// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_tiankechat::{Client, Credentials, ListKnowledgeEntriesOperation};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("tiankechat", "https://chat.open-code.cn", |scenario| {
        assert_eq!(scenario.operation_id, "listKnowledgeEntries");
        let token = SecretString::new(if scenario.name.ends_with("-missing-credentials") {
            ""
        } else {
            "tks_REDACTED_APP_SECRET"
        });
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            Credentials {
                app_id: if scenario.name.ends_with("-short-app-id") {
                    "ap_"
                } else {
                    "ap_REDACTED_APP_ID"
                }
                .into(),
                app_secret: token,
            },
        )])));
        let limit = if scenario.name.ends_with("-oversize") {
            4
        } else {
            2097152
        };
        use sha2::{Digest, Sha256};
        let mut hash = Sha256::new();
        hash.update(scenario.document["randomSeed"].as_str().unwrap());
        hash.update([0u8; 8]);
        let nonce = (!scenario.name.ends_with("-nonce-unavailable"))
            .then(|| hash.finalize()[..16].try_into().unwrap());
        let clock =
            chrono::DateTime::parse_from_rfc3339(scenario.document["fixedClock"].as_str().unwrap())
                .unwrap()
                .into();
        let client = Arc::new(
            Client::with_http_client(
                credentials,
                scenario.http.clone(),
                limit,
                "https://chat.open-code.cn",
            )
            .unwrap(),
        );
        scenario.check(ListKnowledgeEntriesOperation::with_signing_sources(
            client,
            move || clock,
            move || nonce,
        ));
    });
}
