// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use connector::SearchProductsInput as QueryInput;
use dex_connector_onebound as connector;
use dex_connectors_sdk::SecretString;
const ORIGIN: &str = "https://api-gw.onebound.cn";
const CONNECTOR_ID: &str = "onebound";
const OPERATION_ID: &str = "searchProducts";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials {
        api_key: SecretString::new("testKey"),
        api_secret: SecretString::new(if name == "searchProducts-prehashedSecret" {
            "0123456789abcdef0123456789abcdef"
        } else {
            "testSecret"
        }),
    }
}
#[test]
fn replay_go_query() {
    http_query::replay_with(|_, credentials, http, limit, clock| {
        connector::SearchProductsOperation::with_signing_clock(
            credentials,
            http,
            limit,
            ORIGIN,
            clock,
        )
        .unwrap()
    });
}
#[test]
fn rejects_untrusted_origin() {
    use std::sync::Arc;
    let config = connector::Config {
        base_url: "https://user@example.org/prefix".into(),
        ..Default::default()
    };
    let credentials = Arc::new(dex_connectors_sdk::StaticCredentialProvider::new(
        Default::default(),
    ));
    assert!(connector::SearchProductsOperation::new(config, credentials).is_err());
}
