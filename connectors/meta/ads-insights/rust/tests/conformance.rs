// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_meta_ads_insights::Client;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay(
        "meta-ads-insights",
        "https://graph.facebook.com/v25.0",
        |scenario| {
            let token = "test-marketing-token";
            let limit = 1_048_576;
            let credentials = StaticCredentialProvider::new(HashMap::from([(
                scenario.connection.clone(),
                SecretString::new(token),
            )]));
            let client = Arc::new(
                Client::with_http_client(
                    "https://graph.facebook.com/v25.0",
                    limit,
                    Arc::new(credentials),
                    scenario.http.clone(),
                )
                .unwrap_or_else(|failure| panic!("{}: {failure}", scenario.name)),
            );
            match scenario.operation_id {
                "getAd" => scenario.check(client.get_ad()),
                "listAds" => scenario.check(client.list_ads()),
                "listAdSets" => scenario.check(client.list_ad_sets()),
                "listCampaigns" => scenario.check(client.list_campaigns()),
                "getInsights" => scenario.check(client.get_insights()),
                operation => panic!("Unexpected operation {operation}"),
            }
        },
    );
}
