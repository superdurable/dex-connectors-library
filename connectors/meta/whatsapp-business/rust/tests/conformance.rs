// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_meta_whatsapp_business::Client;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
pub mod http_query_operations;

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
    let cases = std::cell::Cell::new(0);
    http_query_operations::replay(
        "whatsapp-business",
        "https://graph.facebook.com",
        |scenario| {
            let material = HashMap::from([(
                scenario.connection.clone(),
                dex_connector_meta_whatsapp_business::Credentials {
                    access_token: SecretString::new("test-system-user-token"),
                },
            )]);
            let client = Arc::new(
                Client::with_http_client(
                    "https://graph.facebook.com",
                    1 << 20,
                    Arc::new(StaticCredentialProvider::new(material)),
                    scenario.http.clone(),
                )
                .unwrap(),
            );
            match scenario.operation_id {
                "listPhoneNumbers" => scenario.check(client.list_phone_numbers()),
                "sendTextMessage" => check_mutation(&scenario, client.send_text_message()),
                "sendTemplateMessage" => check_mutation(&scenario, client.send_template_message()),
                other => panic!("Unknown WhatsApp operation {other}"),
            }
            cases.set(cases.get() + 1);
        },
    );
    assert!(cases.get() >= 44);
}
