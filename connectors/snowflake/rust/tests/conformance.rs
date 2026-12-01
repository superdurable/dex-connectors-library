// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_snowflake::{Client, Config, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[allow(dead_code)]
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
    http_query_operations::replay(
        "snowflake",
        "https://myorg-analytics.snowflakecomputing.com",
        |scenario| {
            if scenario.operation_id != "cancelStatement" {
                return;
            }
            let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
                scenario.connection.clone(),
                Credentials::programmatic_access_token(SecretString::new(
                    "pat-secret-value-0123456789",
                )),
            )])));
            let client = Arc::new(
                Client::with_http_client(
                    Config {
                        account_identifier: "myorg-analytics".into(),
                        ..Config::default()
                    },
                    credentials,
                    scenario.http.clone(),
                )
                .unwrap(),
            );
            check_mutation(&scenario, client.cancel_statement());
        },
    );
}
