// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_quanshi::{Client, Credentials, ListRoomsOperation};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[allow(dead_code)]
#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("quanshi", "https://openapi.quanshicloud.com", |scenario| {
        assert_eq!(scenario.operation_id, "listRooms");
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            Credentials {
                app_id: SecretString::new(if scenario.name == "listRooms-defect" {
                    ""
                } else {
                    "REDACTED_APP_ID"
                }),
                app_secret: SecretString::new("REDACTED_APP_SECRET"),
            },
        )])));
        let client = Arc::new(
            Client::with_http_client(credentials, scenario.http.clone(), 1 << 20).unwrap(),
        );
        let epoch = dex_connectors_sdk::Rfc3339NanoTimestamp::from_wire(
            scenario.document["fixedClock"].as_str().unwrap(),
        )
        .unwrap()
        .unix_nanoseconds();
        let clock =
            std::time::UNIX_EPOCH + std::time::Duration::from_nanos(epoch.try_into().unwrap());
        let mut digest = ring::digest::Context::new(&ring::digest::SHA256);
        digest.update(scenario.document["randomSeed"].as_str().unwrap().as_bytes());
        digest.update(&[0; 8]);
        let nonce = digest.finish().as_ref()[..16].try_into().unwrap();
        scenario.check(ListRoomsOperation::with_signing_sources(
            client,
            move || clock,
            move || Some(nonce),
        ));
    });
}
