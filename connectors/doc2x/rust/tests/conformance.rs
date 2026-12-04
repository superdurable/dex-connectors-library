// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_doc2x::{Client, GetParseStatusInput as QueryInput};
use std::sync::Arc;

mod connector {
    pub(super) type Credentials = dex_connectors_sdk::SecretString;
}

const ORIGIN: &str = "https://v2.doc2x.noedgeai.com";
const CONNECTOR_ID: &str = "doc2x";
const OPERATION_ID: &str = "getParseStatus";

#[path = "support/http_query.rs"]
mod http_query;

fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials::new(if name == "getParseStatus-missing-key" {
        ""
    } else {
        "test-secret"
    })
}

#[test]
fn replay_go_recordings() {
    http_query::replay_with(|name, credentials, transport, default_limit, _clock| {
        let limit = if name == "getParseStatus-oversize" {
            16
        } else {
            default_limit
        };
        Arc::new(Client::with_http_client(ORIGIN, limit, credentials, transport).unwrap())
            .get_parse_status()
    });
}
