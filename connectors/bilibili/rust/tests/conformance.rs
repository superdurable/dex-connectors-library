// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use connector::GetAuthorizedUserInput as QueryInput;
use dex_connector_bilibili as connector;
const ORIGIN: &str = "https://member.bilibili.com";
const CONNECTOR_ID: &str = "bilibili";
const OPERATION_ID: &str = "getAuthorizedUser";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials {
        client_id: "client123".into(),
        app_secret: dex_connectors_sdk::SecretString::new("secret456"),
        access_token: dex_connectors_sdk::SecretString::new(
            if name == "getAuthorizedUser-defect" {
                ""
            } else {
                "token789"
            },
        ),
    }
}
#[test]
fn replay_go_query() {
    http_query::replay_with(|_, credentials, http, limit, _| {
        connector::GetAuthorizedUserOperation::with_signing_sources(
            ORIGIN,
            credentials,
            http,
            limit,
            std::sync::Arc::new(|| Some([0; 16])),
            std::sync::Arc::new(|| {
                std::time::UNIX_EPOCH + std::time::Duration::from_secs(1730185575)
            }),
        )
        .unwrap()
    });
}

#[test]
fn rejects_invalid_endpoint_before_dispatch() {
    for endpoint in [
        "https://member.bilibili.com/x",
        "https://member.bilibili.com/x/../",
        "https://user@member.bilibili.com",
        "https://member.bilibili.com?secret=test",
    ] {
        let credentials = std::sync::Arc::new(dex_connectors_sdk::StaticCredentialProvider::new(
            std::collections::HashMap::new(),
        ));
        let config = connector::Config {
            base_url: endpoint.into(),
            ..connector::Config::default()
        };
        assert!(connector::GetAuthorizedUserOperation::new(config, credentials).is_err());
    }
}
