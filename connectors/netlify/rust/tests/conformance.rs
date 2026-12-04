// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_netlify::Client;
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
    http_query_operations::replay("netlify", "https://api.netlify.com", |scenario| {
        let key = if scenario.name == "sites-missing-credentials" {
            ""
        } else {
            "test-accesstoken"
        };
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            SecretString::new(key),
        )])));
        let client = Arc::new(
            Client::with_http_client(
                "https://api.netlify.com",
                2 << 20,
                credentials,
                scenario.http.clone(),
            )
            .unwrap(),
        );
        match scenario.operation_id {
            "listSites" => scenario.check(client.list_sites()),
            "listDeploys" => scenario.check(client.list_deploys()),
            "getSite" => scenario.check(client.get_site()),
            "getDeploy" => scenario.check(client.get_deploy()),
            "deleteSite" => check_mutation(&scenario, client.delete_site()),
            "cancelDeploy" => check_mutation(&scenario, client.cancel_deploy()),
            _ => panic!("Unrecognized Netlify operation"),
        }
    });
}
