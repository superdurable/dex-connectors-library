// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_close::Client;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[path = "support/mutation_attempts.rs"]
mod mutation_attempts;

fn check_mutation<M: dex_connectors_sdk::Mutation>(
    scenario: &http_query_operations::Scenario<'_>,
    operation: M,
) where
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

#[test]
fn replay_go_recordings() {
    let manifest: serde_json::Value =
        serde_json::from_str(include_str!("../dex-connector.json")).unwrap();
    let operations: std::collections::HashSet<_> = manifest["factories"]
        .as_array()
        .unwrap()
        .iter()
        .map(|factory| factory["operationId"].as_str().unwrap())
        .collect();
    assert!(!operations.is_empty());
    http_query_operations::replay("close", "https://api.close.com", |scenario| {
        let key = if scenario.name == "getLead-missing-key" {
            ""
        } else {
            "test-secret-key"
        };
        if !operations.contains(scenario.operation_id) {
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
            "updateLead" => check_mutation(&scenario, client.update_lead()),
            "updateContact" => check_mutation(&scenario, client.update_contact()),
            "updateOpportunity" => check_mutation(&scenario, client.update_opportunity()),
            "updateTask" => check_mutation(&scenario, client.update_task()),
            "updateNote" => check_mutation(&scenario, client.update_note()),
            "updateCall" => check_mutation(&scenario, client.update_call()),
            "updateEmailDraft" => check_mutation(&scenario, client.update_email_draft()),
            "updateSMSDraft" => check_mutation(&scenario, client.update_sms_draft()),
            "updateMeeting" => check_mutation(&scenario, client.update_meeting()),
            "createLead" => check_mutation(&scenario, client.create_lead()),
            "createContact" => check_mutation(&scenario, client.create_contact()),
            "createOpportunity" => check_mutation(&scenario, client.create_opportunity()),
            "createTask" => check_mutation(&scenario, client.create_task()),
            "createNote" => check_mutation(&scenario, client.create_note()),
            "logCall" => check_mutation(&scenario, client.log_call()),
            "createEmail" => check_mutation(&scenario, client.create_email()),
            "sendEmailDraft" => check_mutation(&scenario, client.send_email_draft()),
            "createSMS" => check_mutation(&scenario, client.create_sms()),
            "sendSMSDraft" => check_mutation(&scenario, client.send_sms_draft()),
            "deleteLead" => check_mutation(&scenario, client.delete_lead()),
            "deleteContact" => check_mutation(&scenario, client.delete_contact()),
            "deleteOpportunity" => check_mutation(&scenario, client.delete_opportunity()),
            "deleteTask" => check_mutation(&scenario, client.delete_task()),
            "deleteNote" => check_mutation(&scenario, client.delete_note()),
            "deleteCall" => check_mutation(&scenario, client.delete_call()),
            "deleteEmail" => check_mutation(&scenario, client.delete_email()),
            "deleteSMS" => check_mutation(&scenario, client.delete_sms()),
            "deleteMeeting" => check_mutation(&scenario, client.delete_meeting()),
            _ => panic!("Unrecognized Close operation"),
        }
    });
}
