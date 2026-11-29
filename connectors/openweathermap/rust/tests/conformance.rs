// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_openweathermap::Client;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay(
        "openweathermap",
        "https://api.openweathermap.org",
        |scenario| {
            let key = if scenario.name == "getCurrentWeather-missing-key" {
                ""
            } else {
                "test-key-123"
            };
            let limit = if scenario.name == "getForecast-oversized" {
                16
            } else {
                1048576
            };
            let credentials = StaticCredentialProvider::new(HashMap::from([(
                scenario.connection.clone(),
                SecretString::new(key),
            )]));
            let client = Arc::new(
                Client::with_http_client(
                    "https://api.openweathermap.org",
                    limit,
                    Arc::new(credentials),
                    scenario.http.clone(),
                )
                .unwrap(),
            );
            match scenario.operation_id {
                "getCurrentWeather" => scenario.check(client.get_current_weather()),
                "getForecast" => scenario.check(client.get_forecast()),
                operation => panic!("Unexpected operation {operation}"),
            }
        },
    );
}
