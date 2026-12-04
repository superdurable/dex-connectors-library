// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use connector::ListWorksheetsInput as QueryInput;
use dex_connector_mingdao as connector;
const ORIGIN: &str = "https://api.mingdao.com";
const CONNECTOR_ID: &str = "mingdao";
const OPERATION_ID: &str = "listWorksheets";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials {
        app_key: dex_connectors_sdk::SecretString::new(if name == "listWorksheets-defect" {
            ""
        } else {
            "app-secret"
        }),
        sign: dex_connectors_sdk::SecretString::new("sign-secret"),
    }
}
#[test]
fn replay_go_query() {
    http_query::replay_with(|_, credentials, http, limit, _| {
        connector::ListWorksheetsOperation::with_http_client(credentials, http, limit).unwrap()
    });
}
