// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use connector::ListAccountsInput as QueryInput;
use dex_connector_basecamp as connector;
use dex_connectors_sdk::SecretString;
const ORIGIN: &str = "https://launchpad.37signals.com";
const CONNECTOR_ID: &str = "basecamp";
const OPERATION_ID: &str = "listAccounts";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(_: &str) -> connector::Credentials {
    connector::Credentials {
        oauth_client_id: "synthetic-client-id".into(),
        oauth_client_secret: SecretString::new("synthetic-client-secret"),
        access_token: SecretString::new("test-basecamp-token"),
        refresh_token: SecretString::new("synthetic-refresh-token"),
    }
}
#[test]
fn replay_go_query() {
    http_query::replay_at_origin(OPERATION_ID, ORIGIN, |name, credentials, http, limit, _| {
        connector::ListAccountsOperation::with_base_url(
            credentials,
            http,
            if name.starts_with("listAccounts-oversized") {
                16
            } else {
                limit
            },
            ORIGIN,
        )
        .unwrap()
    });
}
#[test]
fn rejects_untrusted_origin() {
    use std::sync::Arc;
    let config = connector::Config {
        base_url: "https://user@example.org/prefix".into(),
        ..Default::default()
    };
    let credentials = Arc::new(dex_connectors_sdk::StaticCredentialProvider::new(
        Default::default(),
    ));
    assert!(connector::ListAccountsOperation::new(config, credentials).is_err());
}

fn resource_queries(
    credentials: std::sync::Arc<
        dex_connectors_sdk::StaticCredentialProvider<connector::Credentials>,
    >,
    http: dex_connectors_sdk::providerhttp::ProviderHttpClient,
    limit: usize,
) -> connector::ResourceQueries {
    connector::ResourceQueries::with_base_url(credentials, http, limit, "https://3.basecampapi.com")
        .unwrap()
}
#[test]
fn replay_list_projects() {
    http_query::replay_at_origin(
        "listProjects",
        "https://3.basecampapi.com",
        |_, credentials, http, limit, _| resource_queries(credentials, http, limit).list_projects(),
    );
}
#[test]
fn replay_get_project() {
    http_query::replay_at_origin(
        "getProject",
        "https://3.basecampapi.com",
        |_, credentials, http, limit, _| resource_queries(credentials, http, limit).get_project(),
    );
}
#[test]
fn replay_list_todos() {
    http_query::replay_at_origin(
        "listTodos",
        "https://3.basecampapi.com",
        |_, credentials, http, limit, _| resource_queries(credentials, http, limit).list_todos(),
    );
}
#[test]
fn replay_get_todo() {
    http_query::replay_at_origin(
        "getTodo",
        "https://3.basecampapi.com",
        |_, credentials, http, limit, _| resource_queries(credentials, http, limit).get_todo(),
    );
}
#[test]
fn replay_list_people() {
    http_query::replay_at_origin(
        "listPeople",
        "https://3.basecampapi.com",
        |_, credentials, http, limit, _| resource_queries(credentials, http, limit).list_people(),
    );
}
#[test]
fn replay_list_project_people() {
    http_query::replay_at_origin(
        "listProjectPeople",
        "https://3.basecampapi.com",
        |_, credentials, http, limit, _| {
            resource_queries(credentials, http, limit).list_project_people()
        },
    );
}
#[test]
fn replay_get_person() {
    http_query::replay_at_origin(
        "getPerson",
        "https://3.basecampapi.com",
        |_, credentials, http, limit, _| resource_queries(credentials, http, limit).get_person(),
    );
}
#[test]
fn replay_list_todo_lists() {
    http_query::replay_at_origin(
        "listTodoLists",
        "https://3.basecampapi.com",
        |_, credentials, http, limit, _| {
            resource_queries(credentials, http, limit).list_todo_lists()
        },
    );
}
#[test]
fn replay_get_todo_list() {
    http_query::replay_at_origin(
        "getTodoList",
        "https://3.basecampapi.com",
        |_, credentials, http, limit, _| resource_queries(credentials, http, limit).get_todo_list(),
    );
}
#[test]
fn replay_list_messages() {
    http_query::replay_at_origin(
        "listMessages",
        "https://3.basecampapi.com",
        |_, credentials, http, limit, _| resource_queries(credentials, http, limit).list_messages(),
    );
}
#[test]
fn replay_get_message() {
    http_query::replay_at_origin(
        "getMessage",
        "https://3.basecampapi.com",
        |_, credentials, http, limit, _| resource_queries(credentials, http, limit).get_message(),
    );
}
#[test]
fn replay_list_schedule_entries() {
    http_query::replay_at_origin(
        "listScheduleEntries",
        "https://3.basecampapi.com",
        |_, credentials, http, limit, _| {
            resource_queries(credentials, http, limit).list_schedule_entries()
        },
    );
}
#[test]
fn replay_get_schedule_entry() {
    http_query::replay_at_origin(
        "getScheduleEntry",
        "https://3.basecampapi.com",
        |_, credentials, http, limit, _| {
            resource_queries(credentials, http, limit).get_schedule_entry()
        },
    );
}
