// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_contentful::Client;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("contentful", "https://cdn.contentful.com", |scenario| {
        let token = if scenario.name == "getSpace-missing-token" {
            ""
        } else {
            "test-token"
        };
        let limit = if scenario.name == "listAssets-oversized" {
            16
        } else {
            2097152
        };
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            SecretString::new(token),
        )]));
        let client = Arc::new(
            Client::with_http_client(
                "https://cdn.contentful.com",
                limit,
                Arc::new(credentials),
                scenario.http.clone(),
            )
            .unwrap(),
        );
        match scenario.operation_id {
            "getEntry" => scenario.check(client.get_entry()),
            "listEntries" => scenario.check(client.list_entries()),
            "getAsset" => scenario.check(client.get_asset()),
            "listAssets" => scenario.check(client.list_assets()),
            "getContentType" => scenario.check(client.get_content_type()),
            "listContentTypes" => scenario.check(client.list_content_types()),
            "getSpace" => scenario.check(client.get_space()),
            "listLocales" => scenario.check(client.list_locales()),
            operation => panic!("Unexpected operation {operation}"),
        }
    });
}
