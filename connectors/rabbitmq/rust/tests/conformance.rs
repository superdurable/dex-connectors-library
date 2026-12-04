// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_rabbitmq::Client;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
pub mod http_query_operations;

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
    http_query_operations::replay("rabbitmq", "https://management.example", |scenario| {
        let mut material = HashMap::new();
        if !scenario.name.ends_with("credentials-unavailable") {
            material.insert(
                scenario.connection.clone(),
                dex_connector_rabbitmq::Credentials {
                    username: "observer".into(),
                    password: SecretString::new("sample-password"),
                },
            );
        }
        let client = Arc::new(
            Client::with_http_client(
                "https://management.example",
                1 << 20,
                Arc::new(StaticCredentialProvider::new(material)),
                scenario.http.clone(),
            )
            .unwrap(),
        );
        match scenario.operation_id {
            "publishMessage" => check_mutation(&scenario, client.publish_message()),
            "getQueueMetrics" => scenario.check(client.get_queue_metrics()),
            other => panic!("unknown RabbitMQ operation {other}"),
        }
    });
}
