// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_google_calendar::{Client, Config, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{cell::Cell, collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[path = "support/mutation_attempts.rs"]
mod mutation_attempts;

#[test]
fn replay_google_calendar_operations() {
    let executed = Cell::new(0);
    http_query_operations::replay(
        "google-calendar",
        "https://www.googleapis.com/calendar/v3",
        |scenario| {
            let provider = StaticCredentialProvider::new(HashMap::from([(
                scenario.connection.clone(),
                Credentials {
                    access_token: SecretString::new("calendar-token"),
                    ..Credentials::default()
                },
            )]));
            let client = Arc::new(
                Client::with_http_clients(
                    Config::default(),
                    Arc::new(provider),
                    scenario.http.clone(),
                    scenario.http.clone(),
                )
                .unwrap(),
            );
            match scenario.operation_id {
                "listEvents" => scenario.check(client.list_events()),
                "getEvent" => scenario.check(client.get_event()),
                "queryFreeBusy" => scenario.check(client.query_free_busy()),
                "createEvent" => mutation_attempts::replay(
                    client.create_event(),
                    &scenario.call,
                    scenario.document,
                    || scenario.request_counts(),
                    http_query_operations::same_json_value,
                ),
                "updateEvent" => mutation_attempts::replay(
                    client.update_event(),
                    &scenario.call,
                    scenario.document,
                    || scenario.request_counts(),
                    http_query_operations::same_json_value,
                ),
                operation => panic!(
                    "Unexpected Google Calendar operation {operation} in {}",
                    scenario.name
                ),
            }
            executed.set(executed.get() + 1);
        },
    );
    assert!(executed.get() > 0);
}
