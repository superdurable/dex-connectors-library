// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use connector::LookupAreaCodesInput as QueryInput;
use dex_connector_showapi as connector;
const ORIGIN: &str = "https://route.showapi.com";
const CONNECTOR_ID: &str = "showapi";
const OPERATION_ID: &str = "lookupAreaCodes";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(name: &str) -> connector::Credentials {
    let key = if name.ends_with("-invalid-key") {
        ""
    } else {
        "secretKey"
    };
    dex_connectors_sdk::SecretString::new(key)
}
#[test]
fn replay_go_lookup() {
    http_query::replay_with(|name, credentials, http, _, _| {
        let max_bytes = if name.ends_with("-oversized") {
            8
        } else {
            1 << 20
        };
        connector::LookupAreaCodesOperation::with_base_url(credentials, http, max_bytes, ORIGIN)
            .unwrap()
    });
}
