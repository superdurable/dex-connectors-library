// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_google_search_console::{Client, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[allow(dead_code)] // Other transports use different recording entry points.
#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay_at_origins(
        "google-search-console",
        |path| {
            if path.starts_with("/v1/urlInspection/") {
                "https://inspect.example"
            } else {
                "https://sites.example"
            }
        },
        http_query_operations::check_request_content,
        |scenario| {
            let credentials = StaticCredentialProvider::new(HashMap::from([(
                scenario.connection.clone(),
                Credentials {
                    oauth_client_id: "synthetic-client-id".into(),
                    oauth_client_secret: SecretString::new("synthetic-client-secret"),
                    access_token: SecretString::new(if scenario.name == "listSites-defect" {
                        ""
                    } else {
                        "test-search-console-token"
                    }),
                    refresh_token: SecretString::new("synthetic-refresh-token"),
                },
            )]));
            let client = Arc::new(
                Client::with_http_client(
                    "https://sites.example",
                    "https://inspect.example",
                    1048576,
                    Arc::new(credentials),
                    scenario.http.clone(),
                )
                .unwrap(),
            );
            match scenario.operation_id {
                "listSites" => scenario.check(client.list_sites()),
                "getSite" => scenario.check(client.get_site()),
                "querySearchAnalytics" => scenario.check(client.query_search_analytics()),
                "listSitemaps" => scenario.check(client.list_sitemaps()),
                "getSitemap" => scenario.check(client.get_sitemap()),
                "inspectURL" => scenario.check(client.inspect_url()),
                operation => panic!("Unexpected operation {operation} in {}", scenario.name),
            }
        },
    );
}
