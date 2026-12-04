// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_meiqia::Client;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("meiqia", "https://api.meiqia.com", |scenario| {
        assert_eq!(scenario.operation_id, "getConversation");
        let token = SecretString::new(match scenario.name {
            "getConversation-missing-token" => "",
            "getConversation-bad-token" => "invalid token",
            _ => "private-token",
        });
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            token,
        )])));
        let limit = if scenario.name == "getConversation-oversized" {
            16
        } else {
            1 << 20
        };
        let client =
            Arc::new(Client::with_http_client(credentials, scenario.http.clone(), limit).unwrap());
        scenario.check(client.get_conversation());
    });
}
