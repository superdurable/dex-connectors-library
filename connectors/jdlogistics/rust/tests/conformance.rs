// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use connector::QueryWaybillTraceInput as QueryInput;
use dex_connector_jdlogistics as connector;
const ORIGIN: &str = "https://api.jdl.com";
const CONNECTOR_ID: &str = "jdlogistics";
const OPERATION_ID: &str = "queryWaybillTrace";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(_name: &str) -> connector::Credentials {
    connector::Credentials {
        app_key: ("app123").into(),
        app_secret: dex_connectors_sdk::SecretString::new("secretKey"),
        access_token: dex_connectors_sdk::SecretString::new("token123"),
        customer_code: ("010K123").into(),
    }
}
#[test]
fn replay_go_query() {
    http_query::replay_with(|name, credentials, http, limit, _| {
        let limit = if name == "queryWaybillTrace-oversized" {
            5
        } else {
            limit
        };
        std::sync::Arc::new(
            connector::Client::with_clock(
                "https://api.jdl.com",
                limit,
                credentials,
                http,
                std::sync::Arc::new(|| {
                    std::time::UNIX_EPOCH + std::time::Duration::from_secs(1735758245)
                }),
            )
            .unwrap(),
        )
        .query_waybill_trace()
    });
}
