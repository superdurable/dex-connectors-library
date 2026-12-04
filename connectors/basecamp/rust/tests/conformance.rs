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

#[path = "support/http_query_operations.rs"]
#[allow(dead_code)]
mod http_query_operations;
#[path = "support/mutation_attempts.rs"]
mod mutation_attempts;

fn check_mutation<M: sdk::Mutation>(scenario: &http_query_operations::Scenario<'_>, operation: M)
where
    M::Input: serde::de::DeserializeOwned,
{
    mutation_attempts::replay(
        operation,
        &scenario.call,
        scenario.document,
        || scenario.request_counts(),
        http_query_operations::same_json_value,
    );
}
use dex_connectors_sdk as sdk;
#[test]
fn replay_go_writes() {
    use std::{
        collections::{HashMap, HashSet},
        sync::Arc,
    };
    let declaration: serde_json::Value =
        serde_json::from_str(include_str!("../dex-connector.json")).unwrap();
    let operations: HashSet<_> = declaration["factories"]
        .as_array()
        .unwrap()
        .iter()
        .filter(|f| f["kind"] == "mutation")
        .map(|f| f["operationId"].as_str().unwrap())
        .collect();
    assert!(!operations.is_empty());
    http_query_operations::replay(CONNECTOR_ID, "https://3.basecampapi.com", |scenario| {
        if !operations.contains(scenario.operation_id) {
            return;
        }
        let mut keys = scenario_credentials(scenario.name);
        if scenario.name.ends_with("-credential-missing") {
            keys.refresh_token = sdk::SecretString::new("");
        }
        let provider = Arc::new(sdk::StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            keys,
        )])));
        let actions = connector::ResourceActions::with_base_url(
            provider,
            scenario.http.clone(),
            if scenario.name.ends_with("-ack-too-large") {
                16
            } else {
                1 << 20
            },
            "https://3.basecampapi.com",
        )
        .unwrap();
        match scenario.operation_id {
            "archiveProject" => check_mutation(&scenario, actions.archive_project()),
            "unarchiveProject" => check_mutation(&scenario, actions.unarchive_project()),
            "trashProject" => check_mutation(&scenario, actions.trash_project()),
            "pinMessage" => check_mutation(&scenario, actions.pin_message()),
            "unpinMessage" => check_mutation(&scenario, actions.unpin_message()),
            "trashMessage" => check_mutation(&scenario, actions.trash_message()),
            "completeTodo" => check_mutation(&scenario, actions.complete_todo()),
            "uncompleteTodo" => check_mutation(&scenario, actions.uncomplete_todo()),
            "trashTodo" => check_mutation(&scenario, actions.trash_todo()),
            "trashTodoList" => check_mutation(&scenario, actions.trash_todo_list()),
            "trashScheduleEntry" => check_mutation(&scenario, actions.trash_schedule_entry()),
            "repositionTodo" => check_mutation(&scenario, actions.reposition_todo()),
            "repositionTodoList" => check_mutation(&scenario, actions.reposition_todo_list()),
            "updateProject" => check_mutation(&scenario, actions.update_project()),
            "updateTodoList" => check_mutation(&scenario, actions.update_todo_list()),
            "updateMessage" => check_mutation(&scenario, actions.update_message()),
            "publishMessage" => check_mutation(&scenario, actions.publish_message()),
            "grantProjectAccess" => check_mutation(&scenario, actions.grant_project_access()),
            "revokeProjectAccess" => check_mutation(&scenario, actions.revoke_project_access()),
            "updateTodo" => check_mutation(&scenario, actions.update_todo()),
            "updateScheduleEntry" => check_mutation(&scenario, actions.update_schedule_entry()),
            "createProject" => check_mutation(&scenario, actions.create_project()),
            "createTodoList" => check_mutation(&scenario, actions.create_todo_list()),
            "createTodo" => check_mutation(&scenario, actions.create_todo()),
            "createMessage" => check_mutation(&scenario, actions.create_message()),
            "createScheduleEntry" => check_mutation(&scenario, actions.create_schedule_entry()),
            "enrollPerson" => check_mutation(&scenario, actions.enroll_person()),
            other => panic!("unhandled mutation {other}"),
        }
    });
}
