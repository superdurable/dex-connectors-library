// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_zoho_crm::{Client, Config, Credentials};
use dex_connectors_sdk::{Mutation, MutationAttempt, SecretString, StaticCredentialProvider};
use serde_json::json;
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_operation_recordings() {
    const ORIGIN: &str = "https://www.zohoapis.com/crm/v8";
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
            "upsertRecord" => check_write(&scenario, client.upsert_record()),
            "updateRecord" => check_write(&scenario, client.update_record()),
            operation => panic!(
                "Unexpected Zoho CRM operation {operation} in {}",
                scenario.name
            ),
        }
    });
}

fn check_write<M: Mutation>(scenario: &http_query_operations::Scenario<'_>, operation: M)
where
    M::Input: serde::de::DeserializeOwned,
{
    let document = scenario.document;
    let name = scenario.name;
    let input = serde_json::from_value(document["input"].clone()).unwrap();
    let key = operation.idempotency_key(&scenario.call.id, &input);
    assert_eq!(document["idempotencyKey"], key.as_str(), "{name}");
    let call = scenario.call.with_idempotency_key(key.clone());
    let intermediate = document["intermediate"]
        .as_array()
        .map(Vec::as_slice)
        .unwrap_or_default();
    assert_eq!(
        document["attempts"].as_u64().unwrap_or(1),
        intermediate.len() as u64 + 1,
        "{name}"
    );
    for decision in intermediate {
        let MutationAttempt::Retry {
            failure,
            retry_after_seconds,
        } = operation.invoke(&call, &input)
        else {
            panic!("{name} did not retry");
        };
        assert_eq!(
            decision["failureKind"],
            failure.kind.as_wire_str(),
            "{name}"
        );
        assert_eq!(
            decision["retryAfterMs"].as_f64().unwrap(),
            retry_after_seconds * 1000.0,
            "{name}"
        );
        assert_eq!(
            decision["exchangeCount"],
            scenario.request_counts().0,
            "{name}"
        );
    }
    let expected = &document["expected"];
    match operation.invoke(&call, &input) {
        MutationAttempt::Branch {
            branch,
            value,
            receipt,
            failure,
        } => {
            assert_eq!(expected["retry"], false, "{name}");
            assert_eq!(expected["retryAfterMs"], 0, "{name}");
            assert_eq!(expected["branch"], branch, "{name}");
            let actual = json!(value);
            assert!(
                http_query_operations::same_json_value(&expected["output"], &actual),
                "{name}: expected {}, got {actual}",
                expected["output"]
            );
            assert_eq!(
                expected["failureKind"],
                failure.map_or("", |failure| failure.kind.as_wire_str()),
                "{name}"
            );
            if expected["requestCount"].as_u64().unwrap() > 0 {
                assert_eq!(receipt.idempotency_key, key, "{name}");
            }
        }
        MutationAttempt::Retry {
            failure,
            retry_after_seconds,
        } => {
            assert_eq!(expected["branch"], "", "{name}");
            assert_eq!(expected["retry"], true, "{name}");
            assert_eq!(
                expected["failureKind"],
                failure.kind.as_wire_str(),
                "{name}"
            );
            assert_eq!(
                expected["retryAfterMs"].as_f64().unwrap(),
                retry_after_seconds * 1000.0,
                "{name}"
            );
        }
        MutationAttempt::Uncertain { .. } => {
            panic!("{name} selected uncertain for a repeat-safe write")
        }
    }
    assert_eq!(expected["uncertain"], false, "{name}");
    assert_eq!(
        scenario.request_counts(),
        (
            document["exchanges"].as_array().unwrap().len(),
            expected["requestCount"].as_u64().unwrap() as usize,
        ),
        "{name}"
    );
}
