// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use connector::GetAccountQuotaInput as QueryInput;
use dex_connector_knownsec_zoomeye as connector;
const ORIGIN: &str = "https://api.zoomeye.ai";
const CONNECTOR_ID: &str = "zoomeye";
const OPERATION_ID: &str = "getAccountQuota";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials::new(match name {
        "getAccountQuota-defect" => String::new(),
        _ => "test-zoomeye-api-key".into(),
    })
}
#[test]
fn replay_go_query() {
    http_query::replay_with(|_, credentials, http, limit, _| {
        connector::GetAccountQuotaOperation::with_http_client(credentials, http, limit).unwrap()
    });
}
