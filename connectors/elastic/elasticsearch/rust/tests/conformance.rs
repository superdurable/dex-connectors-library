// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_elastic_elasticsearch::{Client, Config, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[path = "support/mutation_attempts.rs"]
mod mutation_attempts;

fn check_mutation<M: dex_connectors_sdk::Mutation>(
    scenario: &http_query_operations::Scenario<'_>,
    operation: M,
) where
    M::Input: serde::de::DeserializeOwned,
{
    mutation_attempts::replay(
        operation,
        &scenario.call,
        scenario.document,
        || scenario.request_counts(),
        http_query_operations::same_json_value,
    );
}

#[test]
fn replay_go_recordings() {
    let origin = "https://fixture.elasticsearch.test";
    http_query_operations::replay("elasticsearch", origin, |scenario| {
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            Credentials {
                username: if scenario.name == "listIndices-missing-username" {
                    ""
                } else {
                    "dex_reader"
                }
                .into(),
                password: SecretString::new("fake-password"),
            },
        )]));
        let client = Arc::new(
            Client::with_http_client(
                Config {
                    cluster_url: origin.into(),
                    ..Default::default()
                },
                Arc::new(credentials),
                scenario.http.clone(),
            )
            .unwrap(),
        );
        match scenario.operation_id {
            "indexDocument" => check_mutation(&scenario, client.index_document()),
            "deleteDocument" => check_mutation(&scenario, client.delete_document()),
            "getDocument" => scenario.check(client.get_document()),
            "searchDocuments" => scenario.check(client.search_documents()),
            "createIndex" => check_mutation(&scenario, client.create_index()),
            "deleteIndex" => check_mutation(&scenario, client.delete_index()),
            "getIndex" => scenario.check(client.get_index()),
            "listIndices" => scenario.check(client.list_indices()),
            "updateDocument" => check_mutation(&scenario, client.update_document()),
            "createDocument" => check_mutation(&scenario, client.create_document()),
            op => panic!(
                "Unexpected Elasticsearch operation {op} in {}",
                scenario.name
            ),
        }
    });
}
