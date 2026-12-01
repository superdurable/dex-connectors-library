// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_fofa::Client;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("fofa", "https://fofa.info", |scenario| {
        assert_eq!(
            scenario.operation_id, "searchDomainAssets",
            "{}",
            scenario.name
        );
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            SecretString::new("test-secret"),
        )]));
        let client = Arc::new(
            Client::with_http_client(0, Arc::new(credentials), scenario.http.clone()).unwrap(),
        );
        scenario.check(client.search_domain_assets());
    });
}
