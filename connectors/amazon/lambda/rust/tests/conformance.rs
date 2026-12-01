// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_amazon_lambda::{Client, Config, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{
    collections::HashMap,
    sync::Arc,
    time::{Duration, UNIX_EPOCH},
};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replays_go_function_operations() {
    const ENDPOINT: &str = "http://127.0.0.1:12345";
    http_query_operations::replay("amazon-lambda", ENDPOINT, |scenario| {
        let credentials = Credentials::new(
            SecretString::new("AKIALAMBDACONNECTOR"),
            SecretString::new("lambda-test-secret"),
            None,
        );
        let client = Arc::new(
            Client::with_transport(
                Config {
                    endpoint: ENDPOINT.into(),
                    region: "eu-west-1".into(),
                    ..Config::default()
                },
                Arc::new(StaticCredentialProvider::new(HashMap::from([(
                    scenario.connection.clone(),
                    credentials,
                )]))),
                scenario.http.clone(),
                || UNIX_EPOCH + Duration::from_secs(1_793_318_400),
            )
            .unwrap(),
        );
        match scenario.operation_id {
            "getFunction" => scenario.check(client.get_function()),
            "listFunctions" => scenario.check(client.list_functions()),
            "updateFunctionDescription" => {
                check_mutation(&scenario, client.update_function_description())
            }
            "deleteFunction" => check_mutation(&scenario, client.delete_function()),
            _ => panic!("Unknown Lambda operation in {}", scenario.name),
        }
    });
}

#[path = "support/mutation_attempts.rs"]
mod mutation_attempts;

fn check_mutation<M: dex_connectors_sdk::Mutation>(
    scenario: &http_query_operations::Scenario<'_>,
    mutation: M,
) where
    M::Input: serde::de::DeserializeOwned,
{
    mutation_attempts::replay(
        mutation,
        &scenario.call,
        scenario.document,
        || scenario.request_counts(),
        http_query_operations::same_json_value,
    );
}
