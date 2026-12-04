// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_qichacha::{Client, GetEnterpriseBasicDetailsInput as QueryInput};
use std::sync::Arc;

mod connector {
    pub(super) use dex_connector_qichacha::Credentials;
}

const ORIGIN: &str = "https://api.qichacha.com";
const CONNECTOR_ID: &str = "qichacha";
const OPERATION_ID: &str = "getEnterpriseBasicDetails";

#[path = "support/http_query.rs"]
mod http_query;

fn scenario_credentials(_: &str) -> connector::Credentials {
    connector::Credentials {
        app_key: dex_connectors_sdk::SecretString::new("REDACTED_QCC_APP_KEY"),
        secret_key: dex_connectors_sdk::SecretString::new("REDACTED_QCC_SECRET"),
    }
}
#[test]
fn replay_go_recordings() {
    http_query::replay_with(|name, credentials, transport, default_limit, clock| {
        let limit = if name == "getEnterpriseBasicDetails-oversize" {
            16
        } else {
            default_limit
        };
        Arc::new(Client::with_http_client(ORIGIN, limit, credentials, transport, clock).unwrap())
            .get_enterprise_basic_details()
    });
}
