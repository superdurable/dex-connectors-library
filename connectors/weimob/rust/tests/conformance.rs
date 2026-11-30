// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_weimob::{Client, GetStoreBasicInput as QueryInput};
use std::sync::Arc;
mod connector {
    pub(super) use dex_connector_weimob::Credentials;
}
const ORIGIN: &str = "https://dopen.weimob.com";
const CONNECTOR_ID: &str = "weimob";
const OPERATION_ID: &str = "getStoreBasic";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials {
        client_id: "example-client-id".into(),
        shop_id: if name == "getStoreBasic-defect" {
            "bad-shop"
        } else {
            "400019"
        }
        .into(),
        client_secret: dex_connectors_sdk::SecretString::new("REDACTED_CLIENT_SECRET"),
    }
}
#[test]
fn replay_store_profiles() {
    http_query::replay_at_origin(
        "getStoreBasic",
        ORIGIN,
        |name, credentials, http, limit, _| {
            Arc::new(
                Client::with_http_client(
                    ORIGIN,
                    if name == "getStoreBasic-oversized" {
                        5
                    } else {
                        limit
                    },
                    credentials,
                    http,
                )
                .unwrap(),
            )
            .get_store_basic()
        },
    );
}
