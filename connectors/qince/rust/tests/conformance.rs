// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use connector::ListDepartmentsInput as QueryInput;
use dex_connector_qince as connector;
const ORIGIN: &str = "https://openapi.region2.qince.com";
const CONNECTOR_ID: &str = "qince";
const OPERATION_ID: &str = "listDepartments";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials {
        open_id: if name == "listDepartments-defect" {
            ""
        } else {
            "8519670967275282420"
        }
        .to_owned(),
        app_key: dex_connectors_sdk::SecretString::new("2EV5i30kYI6r7Hz817"),
    }
}
#[test]
fn replay_go_query() {
    http_query::replay_with(|_, keys, http, limit, _| {
        connector::ListDepartmentsOperation::with_signing_sources(
            keys,
            http,
            limit,
            ORIGIN,
            std::sync::Arc::new(|| {
                std::time::UNIX_EPOCH + std::time::Duration::from_millis(1731510000000)
            }),
            std::sync::Arc::new(|| Some([0x11; 16])),
        )
        .unwrap()
    });
}
#[test]
fn rejects_untrusted_origin() {
    use std::sync::Arc;
    for origin in [
        "https://example.org/prefix",
        "https://openapi.qince.com/a/..",
        "https://openapi.qince.com.evil.example",
        "http://openapi.qince.com",
    ] {
        let config = connector::Config {
            base_url: origin.into(),
            ..Default::default()
        };
        let credentials = Arc::new(dex_connectors_sdk::StaticCredentialProvider::new(
            Default::default(),
        ));
        assert!(
            connector::ListDepartmentsOperation::new(config, credentials).is_err(),
            "{origin}"
        );
    }
}
