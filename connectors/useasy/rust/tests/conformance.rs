// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_useasy::{Client, ListAgentsInput as QueryInput};
use std::sync::Arc;
mod connector {
    pub(super) use dex_connector_useasy::Credentials;
}
const ORIGIN: &str = "https://openapi.useasy.cn";
const CONNECTOR_ID: &str = "useasy";
const OPERATION_ID: &str = "listAgents";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials {
        app_id: dex_connectors_sdk::SecretString::new(if name == "listAgents-defect" {
            "bad id"
        } else {
            "1011"
        }),
        secret_key: dex_connectors_sdk::SecretString::new("private-test-key"),
    }
}
#[test]
fn replay_agent_pages() {
    http_query::replay_at_origin("listAgents", ORIGIN, |name, credentials, http, limit, _| {
        Arc::new(
            Client::with_http_client(
                ORIGIN,
                if name == "listAgents-oversized" {
                    16
                } else {
                    limit
                },
                || Some((1731510000, 123456)),
                credentials,
                http,
            )
            .unwrap(),
        )
        .list_agents()
    });
}
