// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use connector::ListQRCodesInput as QueryInput;
use dex_connector_caoliao as connector;
const ORIGIN: &str = "https://open.cli.im";
const CONNECTOR_ID: &str = "caoliao";
const OPERATION_ID: &str = "listQRCodes";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials::new(if name == "listQRCodes-defect" {
        ""
    } else {
        "caoliao-test-secret"
    })
}
#[test]
fn replay_go_query() {
    http_query::replay_with(|_, credentials, http, limit, _| {
        connector::ListQRCodesOperation::with_base_url(credentials, http, limit, ORIGIN).unwrap()
    });
}
#[test]
fn rejects_untrusted_origin() {
    use std::sync::Arc;
    let config = connector::Config {
        base_url: "https://example.org/prefix".into(),
        ..Default::default()
    };
    let credentials = Arc::new(dex_connectors_sdk::StaticCredentialProvider::new(
        Default::default(),
    ));
    assert!(connector::ListQRCodesOperation::new(config, credentials).is_err());
}
