// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_dedao::{Client, GetNoteTaskStatusInput as QueryInput};
use std::sync::Arc;

use dex_connector_dedao as connector;
use dex_connectors_sdk::SecretString;

const ORIGIN: &str = "https://openapi.biji.com";
const CONNECTOR_ID: &str = "dedao";
const OPERATION_ID: &str = "getNoteTaskStatus";

#[path = "support/http_query.rs"]
mod http_query;

fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials {
        api_key: SecretString::new(if name == "getNoteTaskStatus-missing-key" {
            ""
        } else {
            "gk_live_test-secret"
        }),
        client_id: SecretString::new(if name == "getNoteTaskStatus-missing-client-id" {
            ""
        } else {
            "cli_test-client"
        }),
    }
}

#[test]
fn replay_go_recordings() {
    http_query::replay_with(|name, credentials, transport, default_limit, _clock| {
        let limit = if name == "getNoteTaskStatus-oversize" {
            16
        } else {
            default_limit
        };
        Arc::new(Client::with_http_client(ORIGIN, limit, credentials, transport).unwrap())
            .get_note_task_status()
    });
}
