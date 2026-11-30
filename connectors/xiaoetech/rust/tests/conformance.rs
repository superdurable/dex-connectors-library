// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_xiaoetech::{Client, ListRootGoodsCategoriesInput as QueryInput};
use std::sync::Arc;
mod connector {
    pub(super) use dex_connector_xiaoetech::Credentials;
}
const ORIGIN: &str = "https://api.xiaoe-tech.com";
const CONNECTOR_ID: &str = "xiaoetech";
const OPERATION_ID: &str = "listRootGoodsCategories";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials {
        client_id: "xop-test".into(),
        app_id: if name == "listRootGoodsCategories-defect" {
            ""
        } else {
            "app-test"
        }
        .into(),
        secret_key: dex_connectors_sdk::SecretString::new("REDACTED_SECRET_KEY"),
    }
}
#[test]
fn replay_root_categories() {
    http_query::replay_at_origin(
        "listRootGoodsCategories",
        ORIGIN,
        |name, credentials, http, limit, _| {
            Arc::new(
                Client::with_http_client(
                    ORIGIN,
                    if name == "listRootGoodsCategories-oversized" {
                        16
                    } else {
                        limit
                    },
                    credentials,
                    http,
                )
                .unwrap(),
            )
            .list_root_goods_categories()
        },
    );
}
