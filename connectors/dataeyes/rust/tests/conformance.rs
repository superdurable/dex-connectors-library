// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_dataeyes::{Client, ReadWebPageInput as QueryInput};
use std::sync::Arc;

mod connector {
    pub(super) type Credentials = dex_connectors_sdk::SecretString;
}

const ORIGIN: &str = "https://api.shuyanai.com";
const CONNECTOR_ID: &str = "dataeyes";
const OPERATION_ID: &str = "readWebPage";

#[path = "support/http_query.rs"]
mod http_query;

fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials::new(if name == "readWebPage-missing-key" {
        ""
    } else {
        "test-secret"
    })
}

#[test]
fn replay_go_recordings() {
    http_query::replay_with(|name, credentials, transport, default_limit, _clock| {
        let limit = if name == "readWebPage-oversize" {
            16
        } else {
            default_limit
        };
        Arc::new(Client::with_http_client(ORIGIN, limit, credentials, transport).unwrap())
            .read_web_page()
    });
}
