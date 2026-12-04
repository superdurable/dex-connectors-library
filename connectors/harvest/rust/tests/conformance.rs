// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_harvest::{Client, Config};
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
fn replay_harvest_operations() {
    http_query_operations::replay("harvest", "https://api.harvestapp.com", |scenario| {
        let token = if scenario.name.ends_with("-invalid-token") {
            ""
        } else {
            "test-secret-key"
        };
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            SecretString::new(token),
        )])));
        let client = Arc::new(
            Client::with_http_client(
                Config {
                    account_id: "123".into(),
                    base_url: "https://api.harvestapp.com".into(),
                    max_response_bytes: if scenario.name.ends_with("-byte-limit") {
                        16
                    } else {
                        0
                    },
                    ..Config::default()
                },
                credentials,
                scenario.http.clone(),
            )
            .unwrap(),
        );
        match scenario.operation_id {
            "listProjects" => scenario.check(client.list_projects()),
            "listTimeEntries" => scenario.check(client.list_time_entries()),
            "listClients" => scenario.check(client.list_clients()),
            "getClient" => scenario.check(client.get_client()),
            "getProject" => scenario.check(client.get_project()),
            "getTimeEntry" => scenario.check(client.get_time_entry()),
            "listUsers" => scenario.check(client.list_users()),
            "getUser" => scenario.check(client.get_user()),
            "getCurrentUser" => scenario.check(client.get_current_user()),
            "listContacts" => scenario.check(client.list_contacts()),
            "getContact" => scenario.check(client.get_contact()),
            "getCompany" => scenario.check(client.get_company()),
            "listTasks" => scenario.check(client.list_tasks()),
            "getTask" => scenario.check(client.get_task()),
            "listInvoices" => scenario.check(client.list_invoices()),
            "getInvoice" => scenario.check(client.get_invoice()),
            "listExpenses" => scenario.check(client.list_expenses()),
            "getExpense" => scenario.check(client.get_expense()),
            "listEstimates" => scenario.check(client.list_estimates()),
            "getEstimate" => scenario.check(client.get_estimate()),
            "updateClient" => check_mutation(&scenario, client.update_client()),
            "updateProject" => check_mutation(&scenario, client.update_project()),
            "createClient" => check_mutation(&scenario, client.create_client()),
            "createContact" => check_mutation(&scenario, client.create_contact()),
            "createEstimate" => check_mutation(&scenario, client.create_estimate()),
            "createExpense" => check_mutation(&scenario, client.create_expense()),
            "createInvoice" => check_mutation(&scenario, client.create_invoice()),
            "createProject" => check_mutation(&scenario, client.create_project()),
            "createTask" => check_mutation(&scenario, client.create_task()),
            "createTimeEntryByDuration" => {
                check_mutation(&scenario, client.create_time_entry_by_duration())
            }
            "createTimeEntryByStartEnd" => {
                check_mutation(&scenario, client.create_time_entry_by_start_end())
            }
            "createUser" => check_mutation(&scenario, client.create_user()),
            "stopTimeEntry" => check_mutation(&scenario, client.stop_time_entry()),
            "updateTimeEntry" => check_mutation(&scenario, client.update_time_entry()),
            "updateUser" => check_mutation(&scenario, client.update_user()),
            "updateContact" => check_mutation(&scenario, client.update_contact()),
            "updateCompany" => check_mutation(&scenario, client.update_company()),
            "updateTask" => check_mutation(&scenario, client.update_task()),
            "updateInvoice" => check_mutation(&scenario, client.update_invoice()),
            "updateExpense" => check_mutation(&scenario, client.update_expense()),
            "updateEstimate" => check_mutation(&scenario, client.update_estimate()),
            "deleteClient" => check_mutation(&scenario, client.delete_client()),
            "deleteProject" => check_mutation(&scenario, client.delete_project()),
            "deleteTimeEntry" => check_mutation(&scenario, client.delete_time_entry()),
            "deleteTimeEntryExternalReference" => {
                check_mutation(&scenario, client.delete_time_entry_external_reference())
            }
            "deleteUser" => check_mutation(&scenario, client.delete_user()),
            "deleteContact" => check_mutation(&scenario, client.delete_contact()),
            "deleteTask" => check_mutation(&scenario, client.delete_task()),
            "deleteInvoice" => check_mutation(&scenario, client.delete_invoice()),
            "deleteExpense" => check_mutation(&scenario, client.delete_expense()),
            "deleteEstimate" => check_mutation(&scenario, client.delete_estimate()),
            operation => panic!("Unexpected Harvest query {operation} in {}", scenario.name),
        }
    });
}
