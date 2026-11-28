// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use connector::QueryTrackingInput as QueryInput;
use dex_connector_kuaidibird as connector;
const ORIGIN: &str = "https://api.kdniao.com";
const CONNECTOR_ID: &str = "kuaidibird";
const OPERATION_ID: &str = "queryTracking";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials {
        business_id: dex_connectors_sdk::SecretString::new(
            if name == "queryTracking-badCredentials" {
                ""
            } else {
                "1237100"
            },
        ),
        api_key: dex_connectors_sdk::SecretString::new("test-api-key"),
    }
}
#[test]
fn replay_go_query() {
    http_query::replay_with(|_, credentials, http, limit, _| {
        std::sync::Arc::new(
            connector::Client::with_http_client("https://api.kdniao.com", limit, credentials, http)
                .unwrap(),
        )
        .query_tracking()
    });
}
