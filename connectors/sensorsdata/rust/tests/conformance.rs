// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use connector::ListCampaignsInput as QueryInput;
use dex_connector_sensorsdata as connector;
const ORIGIN: &str = "https://family.demo.sensorsdata.cn";
const CONNECTOR_ID: &str = "sensorsdata";
const OPERATION_ID: &str = "listCampaigns";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials::new(if name == "listCampaigns-invalid-credentials" {
        ""
    } else {
        "kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk"
    })
}
#[test]
fn replay_go_query() {
    http_query::replay_with(|name, credentials, http, limit, _| {
        connector::ListCampaignsOperation::with_base_url(
            credentials,
            http,
            if name == "listCampaigns-oversize" {
                5
            } else {
                limit
            },
            ORIGIN,
            "production",
        )
        .unwrap()
    });
}
#[test]
fn rejects_untrusted_origin() {
    use std::sync::Arc;
    let config = connector::Config {
        base_url: "https://example.org/prefix".into(),
        project_name: "production".into(),
        ..Default::default()
    };
    let credentials = Arc::new(dex_connectors_sdk::StaticCredentialProvider::new(
        Default::default(),
    ));
    assert!(connector::ListCampaignsOperation::new(config, credentials).is_err());
}
