// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use connector::ListDashboardsPageInput as QueryInput;
use dex_connector_guance as connector;
const ORIGIN: &str = "https://openapi.guance.com";
const CONNECTOR_ID: &str = "guance";
const OPERATION_ID: &str = "listDashboardsPage";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(_: &str) -> connector::Credentials {
    connector::Credentials::new("api-secret")
}
#[test]
fn replay_go_query() {
    http_query::replay_with(|_, credentials, http, limit, _| {
        connector::ListDashboardsPageOperation::with_http_client(credentials, http, limit).unwrap()
    });
}
