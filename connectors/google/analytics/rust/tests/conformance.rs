// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_google_analytics::{Client, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay(
        "google-analytics-4",
        "https://analytics.example",
        |scenario| {
            let credentials = StaticCredentialProvider::new(HashMap::from([(
                scenario.connection.clone(),
                Credentials {
                    oauth_client_id: "synthetic-client-id".into(),
                    oauth_client_secret: SecretString::new("synthetic-client-secret"),
                    access_token: SecretString::new(if scenario.name == "getProperty-defect" {
                        ""
                    } else {
                        "test-analytics-token"
                    }),
                    refresh_token: SecretString::new("synthetic-refresh-token"),
                },
            )]));
            let client = Arc::new(
                Client::with_http_client(
                    "https://analytics.example",
                    "https://analytics.example",
                    2097152,
                    Arc::new(credentials),
                    scenario.http.clone(),
                )
                .unwrap(),
            );
            match scenario.operation_id {
                "runReport" => scenario.check(client.run_report()),
                "getProperty" => scenario.check(client.get_property()),
                "listAudiences" => scenario.check(client.list_audiences()),
                "listProperties" => scenario.check(client.list_properties()),
                "listDataStreams" => scenario.check(client.list_data_streams()),
                "runRealtimeReport" => scenario.check(client.run_realtime_report()),
                operation => panic!("Unexpected operation {operation} in {}", scenario.name),
            }
        },
    );
}
