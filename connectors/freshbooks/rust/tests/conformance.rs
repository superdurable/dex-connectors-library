// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_freshbooks::{Client, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("freshbooks", "https://api.freshbooks.com", |scenario| {
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            Credentials {
                oauth_client_id: "synthetic-client-id".into(),
                oauth_client_secret: SecretString::new("synthetic-client-secret"),
                access_token: SecretString::new(if scenario.name == "getInvoice-missing-token" {
                    ""
                } else {
                    "test-freshbooks-token"
                }),
                refresh_token: SecretString::new("synthetic-refresh-token"),
            },
        )]));
        let client = Arc::new(
            Client::with_http_client(
                "https://api.freshbooks.com",
                "https://dex.example/callback",
                if scenario.name == "listInvoices-oversized" {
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
            "getInvoice" => scenario.check(client.get_invoice()),
            "listInvoices" => scenario.check(client.list_invoices()),
            operation => panic!("Unexpected operation {operation} in {}", scenario.name),
        }
    });
}
