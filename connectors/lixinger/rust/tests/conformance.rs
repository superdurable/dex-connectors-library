// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_lixinger::{Client, ListStockCompaniesInput as QueryInput};
use std::sync::Arc;

mod connector {
    pub(super) type Credentials = dex_connectors_sdk::SecretString;
}

const ORIGIN: &str = "https://open.lixinger.com";
const CONNECTOR_ID: &str = "lixinger";
const OPERATION_ID: &str = "listStockCompanies";

#[path = "support/http_query.rs"]
mod http_query;

fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials::new(if name == "listStockCompanies-missingToken" {
        ""
    } else {
        "private-test-token"
    })
}

#[test]
fn replay_go_recordings() {
    http_query::replay_with(|name, credentials, transport, default_limit, _clock| {
        let limit = if name == "listStockCompanies-oversized" {
            16
        } else {
            default_limit
        };
        Arc::new(Client::with_http_client(ORIGIN, limit, credentials, transport).unwrap())
            .list_stock_companies()
    });
}

#[test]
fn rejects_unofficial_origins_before_resolving_credentials() {
    for origin in [
        "http://open.lixinger.com",
        "https://open.lixinger.com:8443",
        "https://other.example",
        "https://open.lixinger.com/custom",
    ] {
        let config = dex_connector_lixinger::Config {
            base_url: origin.to_owned(),
            ..Default::default()
        };
        let credentials =
            dex_connectors_sdk::StaticCredentialProvider::new(std::collections::HashMap::new());
        assert!(Client::new(config, Arc::new(credentials)).is_err());
    }
}
