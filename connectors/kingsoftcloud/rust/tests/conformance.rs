// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_kingsoftcloud::{Client, ListUsersInput as QueryInput};
use std::sync::Arc;
mod connector {
    pub(super) use dex_connector_kingsoftcloud::Credentials;
}
const ORIGIN: &str = "https://iam.api.ksyun.com";
const CONNECTOR_ID: &str = "kingsoftcloud";
const OPERATION_ID: &str = "listUsers";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(_: &str) -> connector::Credentials {
    connector::Credentials {
        access_key_id: dex_connectors_sdk::SecretString::new("test-access-key-id"),
        secret_access_key: dex_connectors_sdk::SecretString::new("test-secret-access-key"),
    }
}
#[test]
fn replay_user_pages() {
    http_query::replay_at_origin(OPERATION_ID, ORIGIN, |_, credentials, http, limit, _| {
        let config = dex_connector_kingsoftcloud::Config {
            max_response_bytes: limit,
            ..Default::default()
        };
        Arc::new(
            Client::with_http_client(config, credentials, http, || {
                std::time::UNIX_EPOCH + std::time::Duration::from_secs(1628736456)
            })
            .unwrap(),
        )
        .list_users()
    });
}
