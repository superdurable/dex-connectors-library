// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_meta_facebook_lead_ads::Client;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay(
        "facebook-lead-ads",
        "https://graph.facebook.com/v25.0",
        |scenario| {
            let token = if scenario.name.ends_with("-invalidKey") {
                "invalid\nkey"
            } else {
                "test-page-token"
            };
            let limit = if scenario.name.ends_with("-smallLimit") {
                16
            } else {
                1048576
            };
            let credentials = StaticCredentialProvider::new(HashMap::from([(
                scenario.connection.clone(),
                SecretString::new(token),
            )]));
            let client = Arc::new(
                Client::with_http_client(
                    "https://graph.facebook.com/v25.0",
                    limit,
                    Arc::new(credentials),
                    scenario.http.clone(),
                )
                .unwrap(),
            );
            match scenario.operation_id {
                "getLead" => scenario.check(client.get_lead()),
                "listLeadForms" => scenario.check(client.list_lead_forms()),
                "listLeads" => scenario.check(client.list_leads()),
                operation => panic!("Unexpected operation {operation}"),
            }
        },
    );
}
