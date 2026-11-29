// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_fastgpt::{Client, GetDatasetDetailsInput as QueryInput};
use std::sync::Arc;

mod connector {
    pub(super) type Credentials = dex_connectors_sdk::SecretString;
}

const ORIGIN: &str = "https://cloud.fastgpt.cn";
const CONNECTOR_ID: &str = "fastgpt";
const OPERATION_ID: &str = "getDatasetDetails";

#[path = "support/http_query.rs"]
mod http_query;

fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials::new(if name == "getDatasetDetails-missing-key" {
        ""
    } else {
        "private-test-key"
    })
}

#[test]
fn replay_go_recordings() {
    http_query::replay_with(|name, credentials, transport, default_limit, _clock| {
        let limit = if name == "getDatasetDetails-oversize" {
            8
        } else {
            default_limit
        };
        Arc::new(Client::with_http_client(ORIGIN, limit, credentials, transport).unwrap())
            .get_dataset_details()
    });
}
