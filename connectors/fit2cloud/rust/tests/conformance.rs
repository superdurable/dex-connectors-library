// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use connector::ListPostsInput as QueryInput;
use dex_connector_fit2cloud as connector;
const ORIGIN: &str = "https://halo.example.com";
const CONNECTOR_ID: &str = "fit2cloud";
const OPERATION_ID: &str = "listPosts";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials::new(if name == "listPosts-defect" {
        ""
    } else {
        "pat_private-test-key"
    })
}
#[test]
fn replay_go_query() {
    http_query::replay_with(|_, credentials, http, limit, _| {
        connector::ListPostsOperation::with_base_url(credentials, http, limit, ORIGIN).unwrap()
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
    assert!(connector::ListPostsOperation::new(config, credentials).is_err());
}
