// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

#[path = "support/mutation_attempts.rs"]
mod mutation_attempts;
#[path = "support/http_query_operations.rs"]
#[allow(dead_code)]
mod recordings;
fn check_mutation<M: dex_connectors_sdk::Mutation>(
    scenario: &recordings::Scenario<'_>,
    operation: M,
) where
    M::Input: serde::de::DeserializeOwned,
{
    mutation_attempts::replay(
        operation,
        &scenario.call,
        scenario.document,
        || scenario.request_counts(),
        recordings::same_json_value,
    );
}

use dex_connector_google_docs::{Config, Credentials, DocsClient};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};
#[test]
fn replay_google_docs_operations() {
    let checked = std::cell::RefCell::new(std::collections::BTreeSet::new());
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
        match scenario.operation_id {
            "getDocumentText" => scenario.check(client.get_document_text()),
            "appendText" => check_mutation(&scenario, client.append_text()),
            "replaceDocumentText" => check_mutation(&scenario, client.replace_document_text()),
            "createDocument" => return,
            other => panic!("unrecognized Google Docs operation {other}"),
        }
        checked
            .borrow_mut()
            .insert(scenario.operation_id.to_owned());
    });
    let manifest: serde_json::Value =
        serde_json::from_str(include_str!("../dex-connector.json")).unwrap();
    let declared = manifest["factories"]
        .as_array()
        .unwrap()
        .iter()
        .map(|factory| factory["operationId"].as_str().unwrap().to_owned())
        .collect();
    assert_eq!(checked.into_inner(), declared);
}
