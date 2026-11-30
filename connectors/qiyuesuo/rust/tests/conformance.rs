// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_qiyuesuo::{Client, ListContractsInput as QueryInput};
use std::sync::Arc;
mod connector {
    pub(super) use dex_connector_qiyuesuo::Credentials;
}
const ORIGIN: &str = "https://openapi.qiyuesuo.com";
const CONNECTOR_ID: &str = "qiyuesuo";
const OPERATION_ID: &str = "listContracts";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials {
        app_token: dex_connectors_sdk::SecretString::new(if name == "listContracts-defect" {
            "bad id"
        } else {
            "app-token"
        }),
        app_secret: dex_connectors_sdk::SecretString::new("app-secret"),
    }
}
#[test]
fn replay_contract_pages() {
    http_query::replay_at_origin(
        "listContracts",
        ORIGIN,
        |name, credentials, http, limit, _| {
            Arc::new(
                Client::with_http_client(
                    ORIGIN,
                    if name == "listContracts-oversized" {
                        16
                    } else {
                        limit
                    },
                    || Some((1731510000000, "254775d7-3c7c-4e9d-9880-1d4c5fb3dbd0".into())),
                    credentials,
                    http,
                )
                .unwrap(),
            )
            .list_contracts()
        },
    );
}
