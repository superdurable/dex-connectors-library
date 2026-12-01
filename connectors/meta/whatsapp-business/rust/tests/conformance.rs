// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_meta_whatsapp_business::Client;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
pub mod http_query_operations;

#[test]
fn replay_go_recordings() {
    let cases = std::cell::Cell::new(0);
    http_query_operations::replay(
        "whatsapp-business",
        "https://graph.facebook.com",
        |scenario| {
            match scenario.operation_id {
                "listPhoneNumbers" => {}
                "sendTextMessage" | "sendTemplateMessage" => return,
                other => panic!("unknown WhatsApp operation {other}"),
            }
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
            scenario.check(client.list_phone_numbers());
            cases.set(cases.get() + 1);
        },
    );
    assert!(cases.get() >= 11);
}
