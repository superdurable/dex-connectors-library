// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_google_gemini::{Client, Config, ListFileSearchStoresInput as QueryInput};
use std::sync::Arc;
mod connector {
    pub(super) use dex_connector_google_gemini::Credentials;
}
const ORIGIN: &str = "https://generativelanguage.googleapis.com";
const CONNECTOR_ID: &str = "gemini";
const OPERATION_ID: &str = "listFileSearchStores";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(_: &str) -> connector::Credentials {
    connector::Credentials {
        api_key: dex_connectors_sdk::SecretString::new("AIzaSENTINEL-test-key_0123456789"),
    }
}
#[test]
fn replay_list() {
    http_query::replay_at_origin(OPERATION_ID, ORIGIN, |_, credentials, http, limit, _| {
        Arc::new(
            Client::with_http_client(
                Config {
                    max_response_bytes: limit,
                    ..Default::default()
                },
                credentials,
                http,
            )
            .unwrap(),
        )
        .list_file_search_stores()
    });
}
#[test]
fn replay_get() {
    http_query::replay_at_origin(
        "getFileSearchStore",
        ORIGIN,
        |_, credentials, http, limit, _| {
            Arc::new(
                Client::with_http_client(
                    Config {
                        max_response_bytes: limit,
                        ..Default::default()
                    },
                    credentials,
                    http,
                )
                .unwrap(),
            )
            .get_file_search_store()
        },
    );
}
