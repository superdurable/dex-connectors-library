// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_hootsuite::{Client, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replays_go_read_scenarios() {
    const ENDPOINT: &str = "https://platform.hootsuite.com";
    http_query_operations::replay("hootsuite", ENDPOINT, |scenario| {
        let access = if scenario.name == "listSocialProfiles-defect" {
            ""
        } else {
            "test-hootsuite-token"
        };
        let credentials = Credentials {
            client_id: "test-client".into(),
            client_secret: SecretString::new("test-client-secret"),
            access_token: SecretString::new(access),
            refresh_token: SecretString::new("test-refresh-token"),
        };
        let client = Arc::new(
            Client::with_http_client(
                ENDPOINT,
                1 << 20,
                Arc::new(StaticCredentialProvider::new(HashMap::from([(
                    scenario.connection.clone(),
                    credentials,
                )]))),
                scenario.http.clone(),
            )
            .unwrap(),
        );
        match scenario.operation_id {
            "getMessage" => scenario.check(client.get_message()),
            "listScheduledPosts" => scenario.check(client.list_scheduled_posts()),
            "listSocialProfiles" => scenario.check(client.list_social_profiles()),
            "schedulePost" | "deleteMessage" => {}
            _ => panic!("Unknown Hootsuite operation {}", scenario.operation_id),
        }
    });
}
