// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

#[path = "support/http_query_operations.rs"]
#[allow(dead_code)]
mod recordings;
use dex_connector_google_docs::{Config, Credentials, DocsClient};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};
#[test]
fn replay_google_docs_queries() {
    let checked = std::cell::Cell::new(0);
    recordings::replay("google-docs", "https://docs.googleapis.com", |scenario| {
        let keys = Credentials {
            access_token: SecretString::new("docs-token-SENTINEL"),
            ..Default::default()
        };
        let client = DocsClient::with_http_client(
            Config::default(),
            Arc::new(StaticCredentialProvider::new(HashMap::from([(
                scenario.connection.clone(),
                keys,
            )]))),
            scenario.http.clone(),
        )
        .unwrap();
        if scenario.operation_id == "getDocumentText" {
            scenario.check(client.get_document_text());
            checked.set(checked.get() + 1);
        }
    });
    assert!(checked.get() > 0, "missing document read scenarios");
}
