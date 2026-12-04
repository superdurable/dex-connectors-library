// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_gugudata::{Client, SegmentTextInput as QueryInput};
use std::sync::Arc;

mod connector {
    pub(super) type Credentials = dex_connectors_sdk::SecretString;
}

const ORIGIN: &str = "https://api.gugudata.com";
const CONNECTOR_ID: &str = "gugudata";
const OPERATION_ID: &str = "segmentText";

#[path = "support/http_query.rs"]
mod http_query;

fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials::new(if name == "segmentText-missing-credentials" {
        ""
    } else {
        "test-gugudata-app-key"
    })
}

#[test]
fn replay_go_recordings() {
    http_query::replay_with(|name, credentials, transport, default_limit, _clock| {
        let limit = if name == "segmentText-oversize" {
            8
        } else {
            default_limit
        };
        Arc::new(Client::with_http_client(ORIGIN, limit, credentials, transport).unwrap())
            .segment_text()
    });
}
