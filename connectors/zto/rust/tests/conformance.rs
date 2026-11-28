// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use connector::QueryWaybillTraceInput as QueryInput;
use dex_connector_zto as connector;
const ORIGIN: &str = "https://japi.zto.com";
const CONNECTOR_ID: &str = "zto";
const OPERATION_ID: &str = "queryWaybillTrace";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials {
        app_key: (if name == "queryWaybillTrace-defect" {
            ""
        } else {
            "app123"
        })
        .into(),
        app_secret: dex_connectors_sdk::SecretString::new("secretKey"),
    }
}
#[test]
fn replay_go_query() {
    http_query::replay_with(|name, credentials, http, limit, _| {
        let limit = if name == "queryWaybillTrace-oversized" {
            16
        } else {
            limit
        };
        std::sync::Arc::new(
            connector::Client::with_http_client("https://japi.zto.com", limit, credentials, http)
                .unwrap(),
        )
        .query_waybill_trace()
    });
}
