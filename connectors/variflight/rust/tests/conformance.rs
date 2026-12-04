// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_variflight::{Client, GetFlightStatusInput as QueryInput};
use std::sync::Arc;

mod connector {
    pub(super) use dex_connector_variflight::Credentials;
}

const ORIGIN: &str = "https://open-al.variflight.com";
const CONNECTOR_ID: &str = "variflight";
const OPERATION_ID: &str = "getFlightStatus";

#[path = "support/http_query.rs"]
mod http_query;

fn scenario_credentials(_: &str) -> connector::Credentials {
    connector::Credentials {
        app_id: dex_connectors_sdk::SecretString::new("test-app"),
        app_security: dex_connectors_sdk::SecretString::new("test-secret"),
    }
}
#[test]
fn replay_go_recordings() {
    http_query::replay_with(|_, credentials, transport, default_limit, _| {
        Arc::new(Client::with_http_client(default_limit, credentials, transport).unwrap())
            .get_flight_status()
    });
}
