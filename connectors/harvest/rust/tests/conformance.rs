// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_harvest::{Client, Config};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};
#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_harvest_reads() {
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
            _ if scenario.document["idempotencyKey"]
                .as_str()
                .is_some_and(|key| !key.is_empty()) => {}
            operation => panic!("Unexpected Harvest query {operation} in {}", scenario.name),
        }
    });
}
