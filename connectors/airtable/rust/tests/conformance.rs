// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_airtable::{Client, GetRecordInput as QueryInput};
use std::sync::Arc;
mod connector {
    pub(super) use dex_connector_airtable::Credentials;
}
const ORIGIN: &str = "https://api.airtable.com";
const CONNECTOR_ID: &str = "airtable";
const OPERATION_ID: &str = "getRecord";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(_: &str) -> connector::Credentials {
    connector::Credentials {
        personal_access_token: dex_connectors_sdk::SecretString::new(
            "patTESTtoken.0123456789abcdef",
        ),
    }
}
#[test]
fn replay_get_record() {
    http_query::replay_at_origin(OPERATION_ID, ORIGIN, |_, credentials, http, limit, _| {
        Arc::new(Client::with_http_client(ORIGIN, limit, credentials, http).unwrap()).get_record()
    });
}
