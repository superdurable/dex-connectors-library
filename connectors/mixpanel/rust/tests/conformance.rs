// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_mixpanel::{Client, Config, Credentials};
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
    let origin = "https://fixture.mixpanel.com";
    http_query_operations::replay("mixpanel", origin, |scenario| {
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            Credentials {
                service_account_username: SecretString::new("service-user"),
                service_account_secret: SecretString::new("service-secret"),
            },
        )]));
        let client = Arc::new(
            Client::with_http_client(
                Config {
                    project_id: 12345,
                    base_url: origin.into(),
                    export_base_url: format!("{origin}/api/2.0"),
                    query_base_url: format!("{origin}/api/query"),
                    ..Default::default()
                },
                Arc::new(credentials),
                scenario.http.clone(),
            )
            .unwrap(),
        );
        match scenario.operation_id {
            "trackEvent" => check_mutation(&scenario, client.track_event()),
            "exportEvents" => scenario.check(client.export_events()),
            "queryProfiles" => scenario.check(client.query_profiles()),
            "listSavedCohorts" => scenario.check(client.list_saved_cohorts()),
            op => panic!("Unexpected Mixpanel operation {op} in {}", scenario.name),
        }
    });
}
