// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use connector::ListAccountsInput as QueryInput;
use dex_connector_basecamp as connector;
use dex_connectors_sdk::SecretString;
const ORIGIN: &str = "https://launchpad.37signals.com";
const CONNECTOR_ID: &str = "basecamp";
const OPERATION_ID: &str = "listAccounts";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(_: &str) -> connector::Credentials {
    connector::Credentials {
        oauth_client_id: "synthetic-client-id".into(),
        oauth_client_secret: SecretString::new("synthetic-client-secret"),
        access_token: SecretString::new("test-basecamp-token"),
        refresh_token: SecretString::new("synthetic-refresh-token"),
    }
}
#[test]
fn replay_go_query() {
    http_query::replay_operation(|name, credentials, http, limit, _| {
        connector::ListAccountsOperation::with_base_url(
            credentials,
            http,
            if name.starts_with("listAccounts-oversized") {
                16
            } else {
                limit
            },
            ORIGIN,
        )
        .unwrap()
    });
}
#[test]
fn rejects_untrusted_origin() {
    use std::sync::Arc;
    let config = connector::Config {
        base_url: "https://user@example.org/prefix".into(),
        ..Default::default()
    };
    let credentials = Arc::new(dex_connectors_sdk::StaticCredentialProvider::new(
        Default::default(),
    ));
    assert!(connector::ListAccountsOperation::new(config, credentials).is_err());
}
