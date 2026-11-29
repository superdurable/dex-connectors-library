// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use connector::ListDeploymentsInput as QueryInput;
use dex_connector_emq as connector;
const ORIGIN: &str = "https://platform.example.test";
const CONNECTOR_ID: &str = "emq";
const OPERATION_ID: &str = "listDeployments";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials {
        platform_api_key: dex_connectors_sdk::SecretString::new(
            if name == "listDeployments-missing-key" {
                ""
            } else {
                "test-platform-key"
            },
        ),
        platform_api_secret: dex_connectors_sdk::SecretString::new("test-platform-secret"),
    }
}
#[test]
fn replay_go_query() {
    http_query::replay_with(|name, credentials, http, limit, _| {
        connector::ListDeploymentsOperation::with_http_client(
            &format!("{ORIGIN}/public_api/v1"),
            credentials,
            http,
            if name == "listDeployments-oversize" {
                64
            } else {
                limit
            },
        )
        .unwrap()
    });
}

#[test]
fn rejects_invalid_endpoint_before_dispatch() {
    for endpoint in [
        "https://host/public_api/v1/",
        "https://host/other",
        "https://host/x/../public_api/v1",
        "http://127.0.0.2/public_api/v1",
        "https://user@host/public_api/v1",
        "https://host/%70ublic_api/v1",
    ] {
        let credentials = std::sync::Arc::new(dex_connectors_sdk::StaticCredentialProvider::new(
            std::collections::HashMap::new(),
        ));
        let config = connector::Config {
            platform_endpoint: endpoint.into(),
            ..connector::Config::default()
        };
        assert!(connector::ListDeploymentsOperation::new(config, credentials).is_err());
    }
}
