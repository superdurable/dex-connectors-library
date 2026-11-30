// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_doist_todoist::{Client, GetTaskInput as QueryInput};
use std::sync::Arc;
mod connector {
    pub(super) use dex_connector_doist_todoist::Credentials;
}
const ORIGIN: &str = "https://api.todoist.com";
const CONNECTOR_ID: &str = "todoist";
const OPERATION_ID: &str = "getTask";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(_: &str) -> connector::Credentials {
    connector::Credentials {
        api_token: dex_connectors_sdk::SecretString::new("todoist-test-token-never-persist"),
    }
}
#[test]
fn replay_get_task() {
    http_query::replay_at_origin("getTask", ORIGIN, |_, credentials, http, limit, _| {
        Arc::new(
            Client::with_http_client("https://api.todoist.com/api/v1", limit, credentials, http)
                .unwrap(),
        )
        .get_task()
    });
}
#[test]
fn replay_list_tasks() {
    http_query::replay_at_origin("listTasks", ORIGIN, |_, credentials, http, limit, _| {
        Arc::new(
            Client::with_http_client("https://api.todoist.com/api/v1", limit, credentials, http)
                .unwrap(),
        )
        .list_tasks()
    });
}
