// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_lingxing::{Client, Config, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
pub mod http_query_operations;

#[path = "support/multipart_form.rs"]
mod multipart_form;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay_with_content_check(
        "lingxing",
        "https://openapi.lingxing.com",
        check_request,
        |scenario| {
            assert_eq!(scenario.operation_id, "listStores");
            let key = if scenario.name == "listStores-defect" {
                ""
            } else {
                "REDACTED_APP_SECRET"
            };
            let credentials = StaticCredentialProvider::new(HashMap::from([(
                scenario.connection.clone(),
                Credentials {
                    app_id: SecretString::new("REDACTED-APP-ID1"),
                    app_secret: SecretString::new(key),
                },
            )]));
            let client = Arc::new(
                Client::with_http_client(
                    Config::default(),
                    Arc::new(credentials),
                    scenario.http.clone(),
                    || std::time::UNIX_EPOCH + std::time::Duration::from_secs(1794477600),
                )
                .unwrap(),
            );
            scenario.check(client.list_stores());
        },
    );
}

fn check_request(
    request: &dex_connectors_sdk::providerhttp::ProviderHttpRequest,
    exchange: &serde_json::Value,
    scenario: &str,
) {
    if request.method == "GET" {
        assert!(request.body.is_empty());
    }
    let mut headers = std::collections::BTreeMap::new();
    for (name, value) in &request.headers {
        let header = if name.eq_ignore_ascii_case("Content-Type") {
            multipart_form::assert_parts(
                value,
                &request.body,
                &exchange["requestBody"]["$multipart"],
            );
            "multipart/form-data"
        } else {
            value
        };
        headers.entry(name).or_insert_with(Vec::new).push(header);
    }
    assert_eq!(
        serde_json::to_value(headers).unwrap(),
        exchange["requestHeaders"],
        "{scenario}"
    );
}
