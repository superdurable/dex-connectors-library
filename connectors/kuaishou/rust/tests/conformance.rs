// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_kuaishou::{Client, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("kuaishou", "https://open.kuaishou.com", |scenario| {
        assert_eq!(scenario.operation_id, "listUserVideos");
        let token = SecretString::new(if scenario.name.ends_with("-missing-credentials") {
            ""
        } else {
            "token456"
        });
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            Credentials {
                app_id: if scenario.name.ends_with("-invalid-app-id") {
                    "invalid app"
                } else {
                    "app123"
                }
                .into(),
                access_token: token,
            },
        )])));
        let client = Arc::new(
            Client::with_http_client(
                credentials,
                scenario.http.clone(),
                if scenario.name.contains("-oversize") {
                    16
                } else {
                    262144
                },
                "https://open.kuaishou.com",
                20,
            )
            .unwrap(),
        );
        scenario.check(client.list_user_videos());
    });
}
