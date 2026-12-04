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
    let content = format!(r#"{{"waybillNoList":[{}]}}"#, quote(&input.waybill_no));
    let digest = STANDARD.encode(Md5::digest(
        format!("{content}{}", account.app_secret.reveal()).as_bytes(),
    ));
    let body = form_urlencoded::Serializer::new(String::new())
        .extend_pairs([
            ("api_name", "STO_TRACE_QUERY_COMMON"),
            ("content", &content),
            ("data_digest", &digest),
            ("from_appkey", &account.app_key),
            ("from_code", &account.from_code),
            ("to_appkey", "sto_trace_query"),
            ("to_code", "sto_trace_query"),
        ])
        .finish();
    ProviderHttpRequest::new("POST", endpoint)
        .header("Content-Type", "application/x-www-form-urlencoded")
        .header("Accept", "application/json")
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
