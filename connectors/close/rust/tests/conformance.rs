// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_close::Client;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    let manifest: serde_json::Value =
        serde_json::from_str(include_str!("../dex-connector.json")).unwrap();
    let queries: std::collections::HashSet<_> = manifest["factories"]
        .as_array()
        .unwrap()
        .iter()
        .filter(|factory| factory["kind"] == "query")
        .map(|factory| factory["operationId"].as_str().unwrap())
        .collect();
    assert!(!queries.is_empty());
    http_query_operations::replay("close", "https://api.close.com", |scenario| {
        let key = if scenario.name == "getLead-missing-key" {
            ""
        } else {
            "test-secret-key"
        };
        if !queries.contains(scenario.operation_id) {
            return;
        }
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            SecretString::new(key),
        )])));
        let client = Arc::new(
            Client::with_http_client(
                "https://api.close.com/api/v1",
                if scenario.name == "getLead-oversize" {
                    16
                } else {
                    4 << 20
                },
                credentials,
                scenario.http.clone(),
            )
            .unwrap(),
        );
        match scenario.operation_id {
            "listLeads" => scenario.check(client.list_leads()),
            "getLead" => scenario.check(client.get_lead()),
            "listContacts" => scenario.check(client.list_contacts()),
            "getContact" => scenario.check(client.get_contact()),
            "listOpportunities" => scenario.check(client.list_opportunities()),
            "getOpportunity" => scenario.check(client.get_opportunity()),
            "listTasks" => scenario.check(client.list_tasks()),
            "getTask" => scenario.check(client.get_task()),
            "listNotes" => scenario.check(client.list_notes()),
            "getNote" => scenario.check(client.get_note()),
            "listCalls" => scenario.check(client.list_calls()),
            "getCall" => scenario.check(client.get_call()),
            "listEmails" => scenario.check(client.list_emails()),
            "getEmail" => scenario.check(client.get_email()),
            "listSMS" => scenario.check(client.list_sms()),
            "getSMS" => scenario.check(client.get_sms()),
            "listMeetings" => scenario.check(client.list_meetings()),
            "getMeeting" => scenario.check(client.get_meeting()),
            _ => panic!("Unrecognized Close query"),
        }
    });
}
