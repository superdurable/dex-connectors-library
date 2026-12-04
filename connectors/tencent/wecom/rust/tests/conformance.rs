// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_tencent_wecom::Client;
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
    let replayed = std::cell::Cell::new(0);
    http_query_operations::replay("wecom", "https://qyapi.weixin.qq.com", |scenario| {
        use dex_connector_tencent_wecom::Credentials;
        let credentials = match scenario.operation_id {
            "sendGroupRobotMessage" => Credentials::GroupRobot {
                webhook_key: SecretString::new("REDACTED-WEBHOOK-KEY"),
            },
            "sendApplicationMessage" => Credentials::Application {
                corp_id: "ww1a2b3c4d5e6f7a8b".into(),
                agent_id: "1000002".into(),
                corp_secret: SecretString::new("REDACTED_CORP_SECRET"),
            },
            other => panic!("Unexpected WeCom operation {other}"),
        };
        let material = HashMap::from([(scenario.connection.clone(), credentials)]);
        let client = Arc::new(
            Client::with_http_client(
                "https://qyapi.weixin.qq.com",
                1 << 18,
                Arc::new(StaticCredentialProvider::new(material)),
                scenario.http.clone(),
            )
            .unwrap(),
        );
        if scenario.operation_id == "sendApplicationMessage" {
            check_mutation(&scenario, client.send_application_message());
        } else {
            check_mutation(&scenario, client.send_group_robot_message());
        }
        replayed.set(replayed.get() + 1);
    });
    assert!(replayed.get() >= 22);
}
