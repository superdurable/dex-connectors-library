// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use connector::ListAppsPageInput as QueryInput;
use dex_connector_fanruan as connector;
const ORIGIN: &str = "https://api.jiandaoyun.com";
const CONNECTOR_ID: &str = "fanruan";
const OPERATION_ID: &str = "listAppsPage";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials::new(if name == "listAppsPage-missing-credentials" {
        ""
    } else {
        "secret-api-key"
    })
}
#[test]
fn replay_go_query() {
    http_query::replay_with(|name, credentials, http, limit, _| {
        let limit = if name == "listAppsPage-oversize" {
            16
        } else {
            limit
        };
        connector::ListAppsPageOperation::with_http_client(credentials, http, limit).unwrap()
    });
}
