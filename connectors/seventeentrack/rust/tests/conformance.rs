// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use connector::ListTrackedShipmentsInput as QueryInput;
use dex_connector_seventeentrack as connector;
const ORIGIN: &str = "https://api.17track.net";
const CONNECTOR_ID: &str = "seventeentrack";
const OPERATION_ID: &str = "listTrackedShipments";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials::new(match name {
        "listTrackedShipments-invalidKey" => "invalid key",
        _ => "secretTestKey",
    })
}
#[test]
fn replay_go_query() {
    http_query::replay_with(|_, credentials, http, limit, _| {
        connector::ListTrackedShipmentsOperation::with_http_client(credentials, http, limit)
            .unwrap()
    });
}
