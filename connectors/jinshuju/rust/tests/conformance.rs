// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use connector::ListFormsPageInput as QueryInput;
use dex_connector_jinshuju as connector;
const ORIGIN: &str = "https://jinshuju.net";
const CONNECTOR_ID: &str = "jinshuju";
const OPERATION_ID: &str = "listFormsPage";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(_: &str) -> connector::Credentials {
    connector::Credentials::new("access-secret")
}
#[test]
fn replay_go_query() {
    http_query::replay_with(|_, credentials, http, limit, _| {
        connector::ListFormsPageOperation::with_http_client(credentials, http, limit).unwrap()
    });
}
