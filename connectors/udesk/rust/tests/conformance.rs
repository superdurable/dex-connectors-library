// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_udesk::{Client, Credentials, ListTicketStatusesOperation};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[allow(dead_code)]
#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("udesk", "https://fixture.udesk.cn", |scenario| {
        assert_eq!(scenario.operation_id, "listTicketStatuses");
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            Credentials {
                admin_email: SecretString::new(if scenario.name == "listTicketStatuses-defect" {
                    ""
                } else {
                    "REDACTED_ADMIN@example.invalid"
                }),
                api_token: SecretString::new("REDACTED_API_TOKEN"),
            },
        )])));
        let client = Arc::new(
            Client::with_http_client(
                "https://fixture.udesk.cn",
                credentials,
                scenario.http.clone(),
                1 << 20,
            )
            .unwrap(),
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
        scenario.check(ListTicketStatusesOperation::with_signing_sources(
            client,
            move || clock,
            move || Some(nonce),
        ));
    });
}
