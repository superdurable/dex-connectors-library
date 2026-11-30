// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

#[path = "support/http_query_operations.rs"]
#[allow(dead_code)]
mod recordings;
use dex_connector_google_forms::{Config, Credentials, FormsClient};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};
#[test]
fn replay_google_forms_queries() {
    recordings::replay(
        "google-forms",
        "https://forms.googleapis.com/v1",
        |scenario| {
            let keys = Credentials {
                access_token: SecretString::new("forms-token-SENTINEL"),
                ..Default::default()
            };
            let client = FormsClient::with_http_client(
                Config::default(),
                Arc::new(StaticCredentialProvider::new(HashMap::from([(
                    scenario.connection.clone(),
                    keys,
                )]))),
                scenario.http.clone(),
            )
            .unwrap();
            match scenario.operation_id {
                "getForm" => scenario.check(client.get_form()),
                "getResponse" => scenario.check(client.get_response()),
                "listResponses" => scenario.check(client.list_responses()),
                other => panic!("unknown operation {other}"),
            }
        },
    );
}
