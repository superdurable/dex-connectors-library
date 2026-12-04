// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_zego::{Client, Credentials, GetRoomUserCountOperation};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("zego", "https://zim-api.zego.im", |scenario| {
        assert_eq!(scenario.operation_id, "getRoomUserCount");
        let token = SecretString::new(if scenario.name.ends_with("-missing-secret") {
            ""
        } else {
            "test-secret"
        });
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            Credentials {
                app_id: if scenario.name.ends_with("-invalid-app-id") {
                    "012345"
                } else {
                    "12345"
                }
                .into(),
                server_secret: token,
            },
        )])));
        let limit = if scenario.name.ends_with("-oversized") {
            16
        } else {
            1 << 20
        };
        use sha2::{Digest, Sha256};
        let mut hash = Sha256::new();
        hash.update(scenario.document["randomSeed"].as_str().unwrap());
        hash.update([0u8; 8]);
        let nonce = (!scenario.name.ends_with("-nonce-failure"))
            .then(|| hash.finalize()[..8].try_into().unwrap());
        let clock =
            chrono::DateTime::parse_from_rfc3339(scenario.document["fixedClock"].as_str().unwrap())
                .unwrap()
                .into();
        let client =
            Arc::new(Client::with_http_client(credentials, scenario.http.clone(), limit).unwrap());
        scenario.check(GetRoomUserCountOperation::with_signing_sources(
            client,
            move || clock,
            move || nonce,
        ));
    });
}
