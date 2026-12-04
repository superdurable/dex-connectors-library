// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Credentials, QueryTrackingInput};
use base64::{Engine, engine::general_purpose::STANDARD};
use dex_connectors_sdk::providerhttp::ProviderHttpRequest;
use md5::{Digest, Md5};
use serde::Serialize;

#[derive(Serialize)]
struct TrackingParameters<'a> {
    #[serde(rename = "ShipperCode")]
    shipper_code: &'a str,
    #[serde(rename = "LogisticCode")]
    logistic_code: &'a str,
}

pub(super) fn build(
    endpoint: &str,
    account: &Credentials,
    input: &QueryTrackingInput,
) -> ProviderHttpRequest {
    let parameters = TrackingParameters {
        shipper_code: &input.carrier_code,
        logistic_code: &input.tracking_number,
    };
    let content = serde_json::to_string(&parameters).expect("tracking parameters contain strings");
    let mut signer = Md5::new();
    signer.update(content.as_bytes());
    signer.update(account.api_key.reveal().as_bytes());
    let signature = STANDARD.encode(format!("{:x}", signer.finalize()));
    let fields = [
        ("RequestData", content.as_str()),
        ("EBusinessID", account.business_id.reveal()),
        ("RequestType", "1002"),
        ("DataType", "2"),
        ("DataSign", &signature),
    ];
    let body = form_urlencoded::Serializer::new(String::new())
        .extend_pairs(fields)
        .finish();
    ProviderHttpRequest::new(
        "POST",
        format!("{endpoint}/Ebusiness/EbusinessOrderHandle.aspx"),
    )
    .header(
        "Content-Type",
        "application/x-www-form-urlencoded;charset=utf-8",
    )
    .header("Accept", "application/json")
    .body(body.into_bytes())
}
