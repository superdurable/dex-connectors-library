// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_amazon_lambda::{Client, Config, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{
    collections::HashMap,
    sync::Arc,
    time::{Duration, UNIX_EPOCH},
};

#[allow(dead_code)]
#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replays_go_function_reads() {
    const ENDPOINT: &str = "http://127.0.0.1:12345";
    http_query_operations::replay("amazon-lambda", ENDPOINT, |scenario| {
        if !matches!(scenario.operation_id, "getFunction" | "listFunctions") {
            return;
        }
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
        if scenario.operation_id == "getFunction" {
            scenario.check(client.get_function());
        } else {
            scenario.check(client.list_functions());
        }
    });
}
