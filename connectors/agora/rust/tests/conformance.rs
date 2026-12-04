// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use connector::ListRunningAgentsInput as QueryInput;
use dex_connector_agora as connector;
const ORIGIN: &str = "https://api.agora.io";
const CONNECTOR_ID: &str = "agora";
const OPERATION_ID: &str = "listRunningAgents";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials {
        app_id: "1234567890abcdef1234567890abcdef".into(),
        customer_id: "customer-id".into(),
        customer_secret: dex_connectors_sdk::SecretString::new(
            if name == "listRunningAgents-defect" {
                ""
            } else {
                "customer-secret"
            },
        ),
    }
}
#[test]
fn replay_go_query() {
    http_query::replay_with(|_, credentials, http, limit, _| {
        connector::ListRunningAgentsOperation::with_http_client(ORIGIN, credentials, http, limit)
            .unwrap()
    });
}

#[test]
fn rejects_invalid_endpoint_before_dispatch() {
    for endpoint in [
        "https://api.agora.io/x",
        "https://api.agora.io/x/../",
        "https://user@api.agora.io",
        "https://api.agora.io?secret=test",
    ] {
        let credentials = std::sync::Arc::new(dex_connectors_sdk::StaticCredentialProvider::new(
            std::collections::HashMap::new(),
        ));
        let config = connector::Config {
            base_url: endpoint.into(),
            ..connector::Config::default()
        };
        assert!(connector::ListRunningAgentsOperation::new(config, credentials).is_err());
    }
}
