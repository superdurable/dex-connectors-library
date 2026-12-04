// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_pinterest::{Client, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("pinterest", "http://127.0.0.1:12345", |scenario| {
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            Credentials {
                client_id: "fixture-client".into(),
                client_secret: SecretString::new("fixture-secret"),
                refresh_token: SecretString::new("fixture-secret"),
                access_token: SecretString::new("test-pinterest-token"),
            },
        )]));
        let client = Arc::new(
            Client::with_http_client(
                "http://127.0.0.1:12345",
                if scenario.name.starts_with("listPins-oversized") {
                    16
                } else {
                    2 << 20
                },
                Arc::new(credentials),
                scenario.http.clone(),
            )
            .unwrap(),
        );
        match scenario.operation_id {
            "getBoard" => scenario.check(client.get_board()),
            "getPin" => scenario.check(client.get_pin()),
            "listBoards" => scenario.check(client.list_boards()),
            "listBoardPins" => scenario.check(client.list_board_pins()),
            "listBoardSections" => scenario.check(client.list_board_sections()),
            "listBoardSectionPins" => scenario.check(client.list_board_section_pins()),
            "listPins" => scenario.check(client.list_pins()),
            operation => panic!("Unexpected operation {operation} in {}", scenario.name),
        }
    });
}
