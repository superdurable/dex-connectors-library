// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Credentials, QueryWaybillTraceInput};
use chrono::{DateTime, FixedOffset, Utc};
use dex_connectors_sdk::providerhttp::ProviderHttpRequest;
use md5::{Digest, Md5};
use std::time::SystemTime;

pub(super) fn build(
    endpoint: &str,
    account: &Credentials,
    input: &QueryWaybillTraceInput,
    now: SystemTime,
) -> ProviderHttpRequest {
    let timestamp = DateTime::<Utc>::from(now)
        .with_timezone(&FixedOffset::east_opt(8 * 3600).expect("UTC+8"))
        .format("%Y-%m-%d %H:%M:%S")
        .to_string();
    let path = "/ecap/v1/orders/trace/query";
    let body = format!(
        r#"[{{"waybillCode":{},"orderOrigin":1,"customerCode":{}}}]"#,
        quote(&input.waybill_no),
        quote(&account.customer_code)
    );
    let secret = account.app_secret.reveal();
    let canonical = format!(
        "{secret}access_token{}app_key{}method{path}param_json{body}timestamp{timestamp}v2.0{secret}",
        account.access_token.reveal(),
        account.app_key
    );
    let sign = format!("{:X}", Md5::digest(canonical.as_bytes()));
    let query = form_urlencoded::Serializer::new(String::new())
        .extend_pairs([
            ("LOP-DN", "ECAP"),
            ("access_token", account.access_token.reveal()),
            ("app_key", &account.app_key),
            ("sign", &sign),
            ("timestamp", &timestamp),
            ("v", "2.0"),
        ])
        .finish();
    ProviderHttpRequest::new("POST", format!("{endpoint}{path}?{query}"))
        .header("Content-Type", "application/json;charset=UTF-8")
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
