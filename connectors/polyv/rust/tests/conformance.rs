// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_polyv::{Client, ListChannelsInput as QueryInput};
use std::sync::Arc;

mod connector {
    pub(super) use dex_connector_polyv::Credentials;
}

const ORIGIN: &str = "https://api.polyv.net";
const CONNECTOR_ID: &str = "polyv";
const OPERATION_ID: &str = "listChannels";

#[path = "support/http_query.rs"]
mod http_query;

fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials {
        app_id: if name == "listChannels-encoded-account" {
            "app*~+&=/id"
        } else {
            "testappid"
        }
        .into(),
        app_secret: dex_connectors_sdk::SecretString::new(if name == "listChannels-defect" {
            ""
        } else if name == "listChannels-reflection" {
            "987654321"
        } else {
            "test-polyv-secret"
        }),
    }
}

#[test]
fn replay_go_recordings() {
    http_query::replay_with(|name, credentials, transport, default_limit, clock| {
        let limit = if name == "listChannels-oversized" {
            8
        } else {
            default_limit
        };
        Arc::new(Client::with_http_client(clock, limit, credentials, transport).unwrap())
            .list_channels()
    });
}
