// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_rongcloud::{CheckUserOnlineOperation, Client, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("rongcloud", "https://api.rong-api.com", |scenario| {
        assert_eq!(scenario.operation_id, "checkUserOnline");
        let token = SecretString::new(if scenario.name.ends_with("-missing-secret") {
            ""
        } else {
            "REDACTED_APP_SECRET"
        });
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            Credentials {
                app_key: "REDACTED_APP_KEY".into(),
                app_secret: token,
            },
        )])));
        let limit = if scenario.name.ends_with("-oversize") {
            16
        } else {
            65536
        };
        use sha2::{Digest, Sha256};
        let mut hash = Sha256::new();
        hash.update(scenario.document["randomSeed"].as_str().unwrap());
        hash.update([0u8; 8]);
        let nonce = hash.finalize()[..9].try_into().unwrap();
        let clock =
            chrono::DateTime::parse_from_rfc3339(scenario.document["fixedClock"].as_str().unwrap())
                .unwrap()
                .into();
        let client = Arc::new(
            Client::with_http_client(
                credentials,
                scenario.http.clone(),
                limit,
                "https://api.rong-api.com",
            )
            .unwrap(),
        );
        scenario.check(CheckUserOnlineOperation::with_signing_sources(
            client,
            move || clock,
            move || Some(nonce),
        ));
    });
}
