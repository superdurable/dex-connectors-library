// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_yunda::{Client, GetWaybillBalanceInput as QueryInput};
use std::sync::Arc;
mod connector {
    pub(super) use dex_connector_yunda::Credentials;
}
const ORIGIN: &str = "https://openapi.yundaex.com";
const CONNECTOR_ID: &str = "yunda";
const OPERATION_ID: &str = "getWaybillBalance";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials {
        app_key: dex_connectors_sdk::SecretString::new(if name == "getWaybillBalance-defect" {
            ""
        } else {
            "999999"
        }),
        app_secret: dex_connectors_sdk::SecretString::new("REDACTED_APP_SECRET"),
        partner_id: dex_connectors_sdk::SecretString::new(
            if name == "getWaybillBalance-escaped-partner" {
                "合伙人<&>🚚 A"
            } else {
                "REDACTED_PARTNER_ID"
            },
        ),
        baima_secret: dex_connectors_sdk::SecretString::new("REDACTED_BAIMA_SECRET"),
    }
}
#[test]
fn replay_waybill_balances() {
    http_query::replay_at_origin(
        "getWaybillBalance",
        ORIGIN,
        |name, credentials, http, limit, _| {
            Arc::new(
                Client::with_http_client(
                    if name == "getWaybillBalance-oversized" {
                        16
                    } else {
                        limit
                    },
                    credentials,
                    http,
                    || 1731510000000,
                )
                .unwrap(),
            )
            .get_waybill_balance()
        },
    );
}
