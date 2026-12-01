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
        match scenario.operation_id {
            "sendGroupRobotMessage" => {}
            "sendApplicationMessage" => return,
            other => panic!("Unexpected WeCom operation {other}"),
        }
        let material = HashMap::from([(
            scenario.connection.clone(),
            dex_connector_tencent_wecom::Credentials::GroupRobot {
                webhook_key: SecretString::new("REDACTED-WEBHOOK-KEY"),
            },
        )]);
        let client = Arc::new(
            Client::with_http_client(
                "https://qyapi.weixin.qq.com",
                1 << 18,
                Arc::new(StaticCredentialProvider::new(material)),
                scenario.http.clone(),
            )
            .unwrap(),
        );
        check_mutation(&scenario, client.send_group_robot_message());
        replayed.set(replayed.get() + 1);
    });
    assert!(replayed.get() > 0);
}
