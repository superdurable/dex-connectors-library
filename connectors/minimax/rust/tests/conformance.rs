// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use connector::GetTokenPlanRemainsInput as QueryInput;
use dex_connector_minimax as connector;
const ORIGIN: &str = "https://www.minimaxi.com";
const CONNECTOR_ID: &str = "minimax";
const OPERATION_ID: &str = "getTokenPlanRemains";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials::new(match name {
        "getTokenPlanRemains-defect" => String::new(),
        _ => "sk-cp-test-minimax-key".into(),
    })
}
#[test]
fn replay_go_query() {
    http_query::replay_with(|_, credentials, http, limit, _| {
        connector::GetTokenPlanRemainsOperation::with_http_client(credentials, http, limit).unwrap()
    });
}
