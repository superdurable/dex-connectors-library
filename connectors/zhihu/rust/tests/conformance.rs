// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use connector::ListQuotasInput as QueryInput;
use dex_connector_zhihu as connector;
const ORIGIN: &str = "https://developer.zhihu.com";
const CONNECTOR_ID: &str = "zhihu";
const OPERATION_ID: &str = "listQuotas";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials::new(match name {
        "listQuotas-defect" => String::new(),
        _ => "secretTestToken".into(),
    })
}
#[test]
fn replay_go_query() {
    http_query::replay_with(|_, credentials, http, limit, clock| {
        connector::ListQuotasOperation::with_clock(credentials, http, limit, ORIGIN, clock).unwrap()
    });
}
