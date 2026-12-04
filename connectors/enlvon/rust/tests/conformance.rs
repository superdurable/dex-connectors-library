// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_enlvon::{Client, SearchPoliciesInput as QueryInput};
use std::sync::Arc;

mod connector {
    pub(super) type Credentials = dex_connectors_sdk::SecretString;
}

const ORIGIN: &str = "https://enlvon.com";
const CONNECTOR_ID: &str = "enlvon";
const OPERATION_ID: &str = "searchPolicies";

#[path = "support/http_query.rs"]
mod http_query;

fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials::new(if name == "searchPolicies-missing-credentials" {
        ""
    } else {
        "enl_test-secret"
    })
}

#[test]
fn replay_go_recordings() {
    http_query::replay_with(|name, credentials, transport, default_limit, _clock| {
        let limit = if name == "searchPolicies-oversize" {
            5
        } else {
            default_limit
        };
        Arc::new(Client::with_http_client(ORIGIN, limit, credentials, transport).unwrap())
            .search_policies()
    });
}

#[test]
fn rejects_unofficial_origins_before_resolving_credentials() {
    for origin in [
        "http://enlvon.com",
        "https://enlvon.com:8443",
        "https://other.example",
        "https://enlvon.com/custom",
    ] {
        let config = dex_connector_enlvon::Config {
            base_url: origin.to_owned(),
            ..Default::default()
        };
        let credentials =
            dex_connectors_sdk::StaticCredentialProvider::new(std::collections::HashMap::new());
        assert!(Client::new(config, Arc::new(credentials)).is_err());
    }
}
