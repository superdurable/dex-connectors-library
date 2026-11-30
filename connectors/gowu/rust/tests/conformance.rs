// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_gowu::{Client, Credentials, GetAccessClientOperation};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("gowu", "https://api.gowu.net", |scenario| {
        assert_eq!(scenario.operation_id, "getAccessClient");
        let token = SecretString::new(if scenario.name.ends_with("-defect") {
            ""
        } else {
            "REDACTED_GOWU_SECRET"
        });
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            Credentials {
                app_key: if scenario.name.ends_with("-wide-key") {
                    "界".repeat(43)
                } else {
                    "REDACTED_GOWU_APP_KEY".into()
                },
                app_secret: token,
            },
        )])));
        let limit = if scenario.name.ends_with("-oversize") {
            16
        } else {
            262144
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
                "https://api.gowu.net",
            )
            .unwrap(),
        );
        scenario.check(GetAccessClientOperation::with_signing_sources(
            client,
            move || clock,
            move || nonce,
        ));
    });
}
