// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Credentials, QueryWaybillTraceInput};
use base64::{Engine, engine::general_purpose::STANDARD};
use dex_connectors_sdk::providerhttp::ProviderHttpRequest;
use md5::{Digest, Md5};

pub(super) fn build(
    endpoint: &str,
    account: &Credentials,
    input: &QueryWaybillTraceInput,
) -> ProviderHttpRequest {
    let body = format!(r#"{{"billCode":{}}}"#, quote(&input.bill_code));
    let digest = STANDARD.encode(Md5::digest(
        format!("{body}{}", account.app_secret.reveal()).as_bytes(),
    ));
    ProviderHttpRequest::new(
        "POST",
        format!("{endpoint}/zto.merchant.waybill.track.query"),
    )
    .header("Content-Type", "application/json")
    .header("Accept", "application/json")
    .header("X-Appkey", &account.app_key)
    .header("X-Datadigest", digest)
    .body(body.into_bytes())
}
fn quote(value: &str) -> String {
    // Go's JSON encoder escapes these bytes before the provider signature is computed.
    serde_json::to_string(value)
        .expect("serializing a string")
        .replace('&', "\\u0026")
        .replace('<', "\\u003c")
        .replace('>', "\\u003e")
}
