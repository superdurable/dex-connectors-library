// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use connector::CountClassObjectsInput as QueryInput;
use dex_connector_bmob as connector;
const ORIGIN: &str = "https://bmob.example";
const CONNECTOR_ID: &str = "bmob";
const OPERATION_ID: &str = "countClassObjects";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials {
        application_id: dex_connectors_sdk::SecretString::new(
            if name == "countClassObjects-defect" {
                ""
            } else {
                "test-bmob-app"
            },
        ),
        rest_api_key: dex_connectors_sdk::SecretString::new("test-bmob-rest-key"),
    }
}
#[test]
fn replay_go_query() {
    http_query::replay_with(|_, credentials, http, limit, _| {
        connector::CountClassObjectsOperation::with_base_url(credentials, http, limit, ORIGIN)
            .unwrap()
    });
}
