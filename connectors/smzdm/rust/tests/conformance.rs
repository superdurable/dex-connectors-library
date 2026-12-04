// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use connector::SearchProductsInput as QueryInput;
use dex_connector_smzdm as connector;
use dex_connectors_sdk::SecretString;
const ORIGIN: &str = "https://openapi.smzdm.com";
const CONNECTOR_ID: &str = "smzdm";
const OPERATION_ID: &str = "searchProducts";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(name: &str) -> connector::Credentials {
    if name == "searchProducts-defect" {
        connector::Credentials {
            app_key: SecretString::new(""),
            app_secret: SecretString::new(""),
        }
    } else {
        connector::Credentials {
            app_key: SecretString::new("123456789"),
            app_secret: SecretString::new("88888888"),
        }
    }
}
#[test]
fn replay_go_query() {
    http_query::replay_with(|name, credentials, http, limit, _| {
        connector::SearchProductsOperation::with_signing_clock(
            credentials,
            http,
            limit,
            ORIGIN,
            if name == "searchProducts-customSource" {
                "官方 + App"
            } else {
                "dex"
            },
            std::sync::Arc::new(|| {
                std::time::UNIX_EPOCH + std::time::Duration::from_secs(1731510000)
            }),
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
