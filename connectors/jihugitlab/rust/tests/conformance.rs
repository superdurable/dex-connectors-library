// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use connector::ListMemberProjectsInput as QueryInput;
use dex_connector_jihugitlab as connector;
const ORIGIN: &str = "https://jihulab.com";
const CONNECTOR_ID: &str = "jihugitlab";
const OPERATION_ID: &str = "listMemberProjects";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials::new(if name == "listMemberProjects-invalidKey" {
        ""
    } else {
        "private-test-key"
    })
}
#[test]
fn replay_go_query() {
    http_query::replay_with(|_, credentials, http, limit, _| {
        connector::ListMemberProjectsOperation::with_base_url(credentials, http, limit, ORIGIN)
            .unwrap()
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
    assert!(connector::ListMemberProjectsOperation::new(config, credentials).is_err());
}
