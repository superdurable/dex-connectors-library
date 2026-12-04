// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use connector::GetUserProfileInput as QueryInput;
use dex_connector_netease as connector;
const ORIGIN: &str = "https://open.yunxinapi.com";
const CONNECTOR_ID: &str = "netease";
const OPERATION_ID: &str = "getUserProfile";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(_: &str) -> connector::Credentials {
    connector::Credentials {
        app_key: dex_connectors_sdk::SecretString::new("test-app-key"),
        app_secret: dex_connectors_sdk::SecretString::new("test-app-secret"),
    }
}
#[test]
fn replay_go_query() {
    use sha2::{Digest, Sha256};
    let fixture: serde_json::Value =
        serde_json::from_str(include_str!("support/scenarios.json")).unwrap();
    http_query::replay_with(|name, credentials, http, limit, clock| {
        let row = fixture["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|row| row["name"] == name)
            .unwrap();
        let mut digest = Sha256::new();
        digest.update(row["randomSeed"].as_str().unwrap());
        digest.update([0; 8]);
        let nonce: [u8; 16] = digest.finalize()[..16].try_into().unwrap();
        let limit = if name.ends_with("-oversized") {
            4
        } else {
            limit
        };
        connector::GetUserProfileOperation::with_signing_sources(
            ORIGIN,
            credentials,
            http,
            limit,
            std::sync::Arc::new(move || Some(nonce)),
            clock,
        )
        .unwrap()
    });
}
#[test]
fn rejects_invalid_endpoint_before_dispatch() {
    for endpoint in [
        "https://user@open.yunxinapi.com",
        "https://open.yunxinapi.com?secret=test",
    ] {
        let credentials = std::sync::Arc::new(dex_connectors_sdk::StaticCredentialProvider::new(
            std::collections::HashMap::new(),
        ));
        let config = connector::Config {
            base_url: endpoint.into(),
            ..connector::Config::default()
        };
        assert!(connector::GetUserProfileOperation::new(config, credentials).is_err());
    }
}
