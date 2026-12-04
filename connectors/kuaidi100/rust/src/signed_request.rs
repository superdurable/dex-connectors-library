// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Credentials, QueryTrackingInput};
use dex_connectors_sdk::providerhttp::ProviderHttpRequest;
use md5::{Digest, Md5};
use serde::Serialize;

#[derive(Serialize)]
struct TrackingParameters<'a> {
    com: &'a str,
    num: &'a str,
    #[serde(skip_serializing_if = "str::is_empty")]
    phone: &'a str,
    show: &'a str,
    order: &'a str,
}

pub(super) fn build(
    endpoint: &str,
    account: &Credentials,
    input: &QueryTrackingInput,
) -> ProviderHttpRequest {
    let parameters = TrackingParameters {
        com: &input.carrier_code,
        num: &input.tracking_number,
        phone: &input.phone,
        show: "0",
        order: "desc",
    };
    let content = serde_json::to_string(&parameters).expect("tracking parameters contain strings");
    let mut signer = Md5::new();
    signer.update(content.as_bytes());
    signer.update(account.key.reveal().as_bytes());
    signer.update(account.customer.reveal().as_bytes());
    let signature = format!("{:X}", signer.finalize());
    let fields = [
        ("customer", account.customer.reveal()),
        ("param", &content),
        ("sign", &signature),
    ];
    let body = form_urlencoded::Serializer::new(String::new())
        .extend_pairs(fields)
        .finish();
    ProviderHttpRequest::new("POST", format!("{endpoint}/poll/query.do"))
        .header("Content-Type", "application/x-www-form-urlencoded")
        .header("Accept", "application/json")
        .body(body.into_bytes())
}
