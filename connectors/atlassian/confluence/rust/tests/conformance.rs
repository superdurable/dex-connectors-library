// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_atlassian_confluence::{
    Client, Config, Credentials, PageSearchFilter, quote_cql_string,
};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[path = "support/mutation_attempts.rs"]
mod mutation_attempts;

use mutation_attempts::RecoveryState;

#[test]
fn replay_go_operations() {
    let endpoint = "https://api.atlassian.com";
    http_query_operations::replay("confluence", endpoint, |scenario| {
        if !matches!(
            scenario.operation_id,
            "searchPages" | "getPage" | "addComment" | "createPage" | "updatePage"
        ) {
            return;
        }
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            Credentials {
                client_id: "fixture-application".into(),
                client_secret: SecretString::new("fixture-secret"),
                access_token: SecretString::new("confluence-access-token"),
                refresh_token: SecretString::new("fixture-refresh"),
            },
        )]));
        let config = Config {
            cloud_id: "11223344-a1b2-4b33-8c44-def123456789".into(),
            ..Config::default()
        };
        let client = Arc::new(
            Client::with_http_client(config, Arc::new(credentials), scenario.http.clone())
                .unwrap_or_else(|error| panic!("{}: {error}", scenario.name)),
        );
        match scenario.operation_id {
            "searchPages" => scenario.check(client.search_pages()),
            "getPage" => scenario.check(client.get_page()),
            "addComment" => mutation_attempts::replay(
                client.add_comment(),
                &scenario.call,
                scenario.document,
                RecoveryState::RecordedCheckpoint,
                || scenario.request_counts(),
                http_query_operations::same_json_value,
            ),
            "createPage" => mutation_attempts::replay(
                client.create_page(),
                &scenario.call,
                scenario.document,
                RecoveryState::AttemptNumber,
                || scenario.request_counts(),
                http_query_operations::same_json_value,
            ),
            "updatePage" => mutation_attempts::replay(
                client.update_page(),
                &scenario.call,
                scenario.document,
                RecoveryState::RecordedCheckpoint,
                || scenario.request_counts(),
                http_query_operations::same_json_value,
            ),
            _ => unreachable!(),
        }
    });
}

#[test]
fn bounds_cql_literals_and_preserves_order_owned_by_the_filter() {
    assert_eq!(quote_cql_string("a\"b\\c").unwrap(), "\"a\\\"b\\\\c\"");
    assert!(quote_cql_string("a\nb").is_err());
    assert!(quote_cql_string(&"é".repeat(1025)).is_err());
    for clause in ["x = 1) OR (x = 2", "x = 1 ORDER by name", "x = 'unclosed"] {
        assert!(
            PageSearchFilter {
                additional_cql: clause.into(),
                ..PageSearchFilter::default()
            }
            .cql()
            .is_err()
        );
    }
    assert!(
        PageSearchFilter {
            additional_cql: "title = 'order by'".into(),
            ..PageSearchFilter::default()
        }
        .cql()
        .is_ok()
    );
}
