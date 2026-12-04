// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_deel::{Client, GetContractInput as QueryInput};
use std::sync::Arc;
mod connector {
    pub(super) use dex_connector_deel::Credentials;
}
const ORIGIN: &str = "https://api-staging.letsdeel.com/rest";
const CONNECTOR_ID: &str = "deel";
const OPERATION_ID: &str = "getContract";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials {
        api_token: dex_connectors_sdk::SecretString::new(if name == "getContract-missingToken" {
            ""
        } else {
            "sample-deel-api-token"
        }),
    }
}
#[test]
fn replay_get_contract() {
    http_query::replay_at_origin("getContract", ORIGIN, |_, credentials, http, limit, _| {
        Arc::new(Client::with_http_client(ORIGIN, limit, credentials, http).unwrap()).get_contract()
    });
}
#[test]
fn replay_list_contracts() {
    http_query::replay_at_origin("listContracts", ORIGIN, |_, credentials, http, limit, _| {
        Arc::new(Client::with_http_client(ORIGIN, limit, credentials, http).unwrap())
            .list_contracts()
    });
}
#[test]
fn replay_list_contract_tasks() {
    http_query::replay_at_origin(
        "listContractTasks",
        ORIGIN,
        |_, credentials, http, limit, _| {
            Arc::new(Client::with_http_client(ORIGIN, limit, credentials, http).unwrap())
                .list_contract_tasks()
        },
    );
}
#[test]
fn replay_list_contract_amendments() {
    http_query::replay_at_origin(
        "listContractAmendments",
        ORIGIN,
        |_, credentials, http, limit, _| {
            Arc::new(Client::with_http_client(ORIGIN, limit, credentials, http).unwrap())
                .list_contract_amendments()
        },
    );
}
#[test]
fn replay_list_termination_reasons() {
    http_query::replay_at_origin(
        "listTerminationReasons",
        ORIGIN,
        |_, credentials, http, limit, _| {
            Arc::new(Client::with_http_client(ORIGIN, limit, credentials, http).unwrap())
                .list_termination_reasons()
        },
    );
}
