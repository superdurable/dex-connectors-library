// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_kf5::Client;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("kf5", "https://sample.kf5.com", |scenario| {
        assert_eq!(scenario.operation_id, "getTicket");
        let token = SecretString::new(match scenario.name {
            "getTicket-missing-token" => "",
            "getTicket-bad-token" => "invalid token",
            _ => "private-token",
        });
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            dex_connector_kf5::Credentials {
                subdomain: if scenario.name.ends_with("-invalid-tenant") {
                    "a.b"
                } else {
                    "sample"
                }
                .into(),
                email: SecretString::new(if scenario.name.ends_with("-invalid-email") {
                    "x@y@z"
                } else {
                    "agent@example.com"
                }),
                api_token: token,
            },
        )])));
        let limit = if scenario.name == "getTicket-oversized" {
            16
        } else {
            1 << 20
        };
        let client =
            Arc::new(Client::with_http_client(credentials, scenario.http.clone(), limit).unwrap());
        scenario.check(client.get_ticket());
    });
}
