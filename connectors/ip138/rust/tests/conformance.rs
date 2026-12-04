// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use connector::GetTokenUsageInput as QueryInput;
use dex_connector_ip138 as connector;
const ORIGIN: &str = "https://api.ip138.com";
const CONNECTOR_ID: &str = "ip138";
const OPERATION_ID: &str = "getTokenUsage";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials::new(match name {
        "getTokenUsage-defect" => String::new(),
        _ => "test-secret".into(),
    })
}
#[test]
fn replay_go_query() {
    http_query::replay_with(|_, credentials, http, limit, _| {
        connector::GetTokenUsageOperation::with_http_client(credentials, http, limit).unwrap()
    });
}
