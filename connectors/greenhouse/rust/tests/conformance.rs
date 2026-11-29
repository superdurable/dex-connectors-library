// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_greenhouse::{Client, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("greenhouse", "http://127.0.0.1:12345/v3", |scenario| {
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            Credentials {
                client_id: "synthetic-client-id".into(),
                client_secret: SecretString::new(
                    if scenario.name == "getCandidate-shared-credential" {
                        ""
                    } else {
                        "synthetic-client-secret"
                    },
                ),
                access_token: SecretString::new(if scenario.name == "getCandidate-missing-token" {
                    ""
                } else {
                    "sample-access-token"
                }),
            },
        )]));
        let client = Arc::new(
            Client::with_http_client(
                "http://127.0.0.1:12345/v3",
                if matches!(
                    scenario.name,
                    "listCandidates-oversized" | "listCandidates-server-before-body-limit"
                ) {
                    16
                } else {
                    1 << 20
                },
                Arc::new(credentials),
                scenario.http.clone(),
            )
            .unwrap(),
        );
        match scenario.operation_id {
            "getCandidate" => scenario.check(client.get_candidate()),
            "listCandidates" => scenario.check(client.list_candidates()),
            operation => panic!("Unexpected operation {operation} in {}", scenario.name),
        }
    });
}
