// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use connector::GetSubscriberCountInput as QueryInput;
use dex_connector_wxpusher as connector;
const ORIGIN: &str = "https://wxpusher.zjiecode.com";
const CONNECTOR_ID: &str = "wxpusher";
const OPERATION_ID: &str = "getSubscriberCount";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials::new(match name {
        "getSubscriberCount-defect" => String::new(),
        _ => "AT_dummy".into(),
    })
}
#[test]
fn replay_go_query() {
    http_query::replay_with(|_, credentials, http, limit, _| {
        connector::GetSubscriberCountOperation::with_http_client(credentials, http, limit).unwrap()
    });
}
