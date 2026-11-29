// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_tushare::{Client, GetTradingDayInput as QueryInput};
use std::sync::Arc;

mod connector {
    pub(super) type Credentials = dex_connectors_sdk::SecretString;
}

const ORIGIN: &str = "https://api.tushare.pro";
const CONNECTOR_ID: &str = "tushare";
const OPERATION_ID: &str = "getTradingDay";

#[path = "support/http_query.rs"]
mod http_query;

fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials::new(if name == "getTradingDay-defect" {
        ""
    } else {
        "test-secret"
    })
}

#[test]
fn replay_go_recordings() {
    http_query::replay_with(|name, credentials, transport, default_limit, _clock| {
        let limit = if name == "getTradingDay-oversized" {
            16
        } else {
            default_limit
        };
        Arc::new(Client::with_http_client(ORIGIN, limit, credentials, transport).unwrap())
            .get_trading_day()
    });
}
