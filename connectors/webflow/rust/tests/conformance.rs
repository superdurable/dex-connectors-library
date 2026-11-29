// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_webflow::Client;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("webflow", "https://api.webflow.com", |scenario| {
        let key = if scenario.name == "getCollection-missing-token" {
            ""
        } else {
            "test-token"
        };
        let limit = if scenario.name == "listCollectionItems-oversized" {
            16
        } else {
            2097152
        };
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            SecretString::new(key),
        )]));
        let client = Arc::new(
            Client::with_http_client(
                "https://api.webflow.com/v2",
                limit,
                Arc::new(credentials),
                scenario.http.clone(),
            )
            .unwrap(),
        );
        match scenario.operation_id {
            "listCollections" => scenario.check(client.list_collections()),
            "getCollection" => scenario.check(client.get_collection()),
            "listCollectionItems" => scenario.check(client.list_collection_items()),
            "getCollectionItem" => scenario.check(client.get_collection_item()),
            "listLiveCollectionItems" => scenario.check(client.list_live_collection_items()),
            "getLiveCollectionItem" => scenario.check(client.get_live_collection_item()),
            operation => panic!("Unexpected operation {operation}"),
        }
    });
}
