// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_customerio::Client;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("customerio", "https://api.customer.io", |scenario| {
        let key = if scenario.name == "listCampaigns-defect" {
            ""
        } else {
            "sample-customerio-private-key"
        };
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            SecretString::new(key),
        )])));
        let client = Arc::new(
            Client::with_http_client(
                "https://api.customer.io",
                1 << 20,
                credentials,
                scenario.http.clone(),
            )
            .unwrap(),
        );
        match scenario.operation_id {
            "getCustomersByEmail" => scenario.check(client.get_customers_by_email()),
            "getCampaign" => scenario.check(client.get_campaign()),
            "listCampaigns" => scenario.check(client.list_campaigns()),
            "getCampaignMetrics" => scenario.check(client.get_campaign_metrics()),
            _ => panic!("Unrecognized Customer.io query"),
        }
    });
}
