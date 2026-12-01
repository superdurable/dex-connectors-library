// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_zoho_crm::{Client, Config, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_read_recordings() {
    use std::cell::Cell;
    const ORIGIN: &str = "https://www.zohoapis.com/crm/v8";
    let exercised_reads = Cell::new(0);
    http_query_operations::replay("zoho-crm", ORIGIN, |scenario| {
        let credentials = Credentials {
            auth_method: "zoho-us-oauth".into(),
            api_domain: "https://www.zohoapis.com".into(),
            access_token: SecretString::new("synthetic-access"),
            refresh_token: SecretString::new(""),
            client_id: String::new(),
            client_secret: SecretString::new(""),
        };
        let provider = StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            credentials,
        )]));
        let client = Arc::new(
            Client::with_http_clients(
                Config::default(),
                Arc::new(provider),
                scenario.http.clone(),
                scenario.http.clone(),
                None,
            )
            .unwrap(),
        );
        match scenario.operation_id {
            "findRecords" => scenario.check(client.find_records()),
            "getRecord" => scenario.check(client.get_record()),
            "listModifiedRecords" => scenario.check(client.list_modified_records()),
            "listModuleFields" => scenario.check(client.list_module_fields()),
            "upsertRecord" | "updateRecord" => return,
            operation => panic!(
                "Unexpected Zoho CRM operation {operation} in {}",
                scenario.name
            ),
        }
        exercised_reads.set(exercised_reads.get() + 1);
    });
    assert!(exercised_reads.get() > 0);
}
