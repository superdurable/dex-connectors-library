// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_miro::Client;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("miro", "https://api.miro.com/v2", |scenario| {
        let token = "sample-miro-access-token";
        let limit = 1_048_576;
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            SecretString::new(token),
        )]));
        let client = Arc::new(
            Client::with_http_client(
                "https://api.miro.com/v2",
                limit,
                Arc::new(credentials),
                scenario.http.clone(),
            )
            .unwrap_or_else(|failure| panic!("{}: {failure}", scenario.name)),
        );
        match scenario.operation_id {
            "listBoards" => scenario.check(client.list_boards()),
            "getBoard" => scenario.check(client.get_board()),
            "listBoardItems" => scenario.check(client.list_board_items()),
            "getBoardItem" => scenario.check(client.get_board_item()),
            "listBoardMembers" => scenario.check(client.list_board_members()),
            operation => panic!("Unexpected operation {operation}"),
        }
    });
}
