// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use connector::QueryTrackingInput as QueryInput;
use dex_connector_kuaidi100 as connector;
const ORIGIN: &str = "https://poll.kuaidi100.com";
const CONNECTOR_ID: &str = "kuaidi100";
const OPERATION_ID: &str = "queryTracking";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials {
        customer: dex_connectors_sdk::SecretString::new(
            if name == "queryTracking-badCredentials" {
                ""
            } else {
                "test-customer"
            },
        ),
        key: dex_connectors_sdk::SecretString::new("test-key"),
    }
}
#[test]
fn replay_go_query() {
    http_query::replay_with(|_, credentials, http, limit, _| {
        std::sync::Arc::new(
            connector::Client::with_http_client(
                "https://poll.kuaidi100.com",
                limit,
                credentials,
                http,
            )
            .unwrap(),
        )
        .query_tracking()
    });
}
