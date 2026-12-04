// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use connector::GetShipmentStatusCountsInput as QueryInput;
use dex_connector_fiftyonetracking as connector;
const ORIGIN: &str = "https://api.51tracking.com";
const CONNECTOR_ID: &str = "fiftyonetracking";
const OPERATION_ID: &str = "getShipmentStatusCounts";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials::new(match name {
        "getShipmentStatusCounts-defect" => String::new(),
        _ => "secretTestKey".into(),
    })
}
#[test]
fn replay_go_query() {
    http_query::replay_with(|_, credentials, http, limit, _| {
        connector::GetShipmentStatusCountsOperation::with_http_client(credentials, http, limit)
            .unwrap()
    });
}
