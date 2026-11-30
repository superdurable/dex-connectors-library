// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_youzan::{Client, GetShopBasicInput as QueryInput};
use std::sync::Arc;

mod connector {
    pub(super) use dex_connector_youzan::Credentials;
}

const ORIGIN: &str = "https://open.youzanyun.com";
const CONNECTOR_ID: &str = "youzan";
const OPERATION_ID: &str = "getShopBasic";

#[path = "support/http_query.rs"]
mod http_query;

fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials {
        access_token: dex_connectors_sdk::SecretString::new(if name == "getShopBasic-defect" {
            ""
        } else {
            "sample-test-token"
        }),
    }
}
#[test]
fn replay_go_recordings() {
    http_query::replay_with(|name, credentials, transport, limit, _| {
        Arc::new(
            Client::with_http_client(
                ORIGIN,
                if name == "getShopBasic-oversized" {
                    16
                } else {
                    limit
                },
                credentials,
                transport,
            )
            .unwrap(),
        )
        .get_shop_basic()
    });
}
