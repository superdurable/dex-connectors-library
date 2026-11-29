// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use connector::ListUploadedAppsInput as QueryInput;
use dex_connector_pgyer as connector;
const ORIGIN: &str = "https://www.pgyer.com";
const CONNECTOR_ID: &str = "pgyer";
const OPERATION_ID: &str = "listUploadedApps";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(_: &str) -> connector::Credentials {
    connector::Credentials::new("secretKey")
}
#[test]
fn replay_go_query() {
    http_query::replay_with(|_, credentials, http, limit, _| {
        connector::ListUploadedAppsOperation::with_base_url(credentials, http, limit, ORIGIN)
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
    assert!(connector::ListUploadedAppsOperation::new(config, credentials).is_err());
}
