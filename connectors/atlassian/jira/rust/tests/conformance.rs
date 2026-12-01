// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_atlassian_jira::{Client, Config, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[path = "support/mutation_attempts.rs"]
mod mutation_attempts;

#[test]
fn replays_go_operation_scenarios() {
    let origin =
        "https://api.atlassian.com/ex/jira/e8593910-abe3-4b2e-8a84-b790ff56a2db/rest/api/3";
    http_query_operations::replay("jira", origin, |scenario| {
        if !matches!(
            scenario.operation_id,
            "getIssue" | "searchIssues" | "createIssue" | "addComment" | "transitionIssue"
        ) {
            return;
        }
        let provider = StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            Credentials {
                client_id: "fixture-app".into(),
                client_secret: SecretString::new("fixture-secret"),
                access_token: SecretString::new("jira-access-token"),
                refresh_token: SecretString::new("fixture-refresh"),
            },
        )]));
        let config = Config {
            cloud_id: "e8593910-abe3-4b2e-8a84-b790ff56a2db".into(),
            ..Config::default()
        };
        let client = Arc::new(
            Client::with_http_client(config, Arc::new(provider), scenario.http.clone())
                .unwrap_or_else(|error| panic!("{}: {error}", scenario.name)),
        );
        match scenario.operation_id {
            "getIssue" => scenario.check(client.get_issue()),
            "searchIssues" => scenario.check(client.search_issues()),
            "createIssue" => mutation_attempts::replay(
                client.create_issue(),
                &scenario.call,
                scenario.document,
                || scenario.request_counts(),
                http_query_operations::same_json_value,
            ),
            "addComment" => mutation_attempts::replay(
                client.add_comment(),
                &scenario.call,
                scenario.document,
                || scenario.request_counts(),
                http_query_operations::same_json_value,
            ),
            "transitionIssue" => mutation_attempts::replay(
                client.transition_issue(),
                &scenario.call,
                scenario.document,
                || scenario.request_counts(),
                http_query_operations::same_json_value,
            ),
            _ => unreachable!(),
        }
    });
}
