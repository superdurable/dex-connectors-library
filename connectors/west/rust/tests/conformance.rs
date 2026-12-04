// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use connector::ListDomainsInput as QueryInput;
use dex_connector_west as connector;
const ORIGIN: &str = "https://api.west.cn";
const CONNECTOR_ID: &str = "west";
const OPERATION_ID: &str = "listDomains";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(_: &str) -> connector::Credentials {
    connector::Credentials {
        username: "zhangsan".into(),
        api_password: dex_connectors_sdk::SecretString::new("REDACTED_API_PASSWORD"),
    }
}
#[test]
fn replay_go_query() {
    http_query::replay_with(|name, credentials, http, _, clock| {
        let limit = if name.ends_with("-oversized") {
            8
        } else {
            2 << 20
        };
        connector::ListDomainsOperation::with_base_url(credentials, http, limit, ORIGIN, clock)
            .unwrap()
    });
}
#[test]
fn rejects_untrusted_origin() {
    use std::sync::Arc;
    let config = connector::Config {
        base_url: "https://example.org/prefix".into(),
        ..Default::default()
    };
    let credentials = Arc::new(dex_connectors_sdk::StaticCredentialProvider::new(
        Default::default(),
    ));
    assert!(connector::ListDomainsOperation::new(config, credentials).is_err());
}
