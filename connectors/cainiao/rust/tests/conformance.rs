// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use connector::QueryWaybillTraceInput as QueryInput;
use dex_connector_cainiao as connector;
const ORIGIN: &str = "https://eco.taobao.com";
const CONNECTOR_ID: &str = "cainiao";
const OPERATION_ID: &str = "queryWaybillTrace";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials {
        app_key: (if name == "queryWaybillTrace-missing-credentials" {
            ""
        } else {
            "123456"
        })
        .into(),
        app_secret: dex_connectors_sdk::SecretString::new("secretKey"),
        session_key: dex_connectors_sdk::SecretString::new("sessionToken"),
    }
}
#[test]
fn replay_go_query() {
    http_query::replay_with(|name, credentials, http, limit, _| {
        let limit = if name == "queryWaybillTrace-oversized" {
            8
        } else {
            limit
        };
        std::sync::Arc::new(
            connector::Client::with_clock(
                "https://eco.taobao.com/router/rest",
                limit,
                credentials,
                http,
                std::sync::Arc::new(|| {
                    std::time::UNIX_EPOCH + std::time::Duration::from_secs(1792654000)
                }),
            )
            .unwrap(),
        )
        .query_waybill_trace()
    });
}
