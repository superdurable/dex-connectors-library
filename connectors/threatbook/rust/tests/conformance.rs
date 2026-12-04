// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_threatbook::{CheckIPReputationInput as QueryInput, Client};
use std::sync::Arc;
mod connector {
    pub(super) use dex_connector_threatbook::Credentials;
}
const ORIGIN: &str = "https://api.threatbook.cn";
const CONNECTOR_ID: &str = "threatbook";
const OPERATION_ID: &str = "checkIPReputation";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials {
        api_key: dex_connectors_sdk::SecretString::new(if name == "checkIPReputation-defect" {
            ""
        } else {
            "test-secret"
        }),
    }
}
#[test]
fn replay_ip_reputation() {
    http_query::replay_at_origin(OPERATION_ID, ORIGIN, |_, credentials, http, limit, _| {
        Arc::new(Client::with_http_client(limit, credentials, http).unwrap()).check_ip_reputation()
    });
}
