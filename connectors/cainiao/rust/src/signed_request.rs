// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Credentials, QueryWaybillTraceInput};
use chrono::{DateTime, FixedOffset, Utc};
use dex_connectors_sdk::providerhttp::ProviderHttpRequest;
use hmac::{Hmac, Mac};
use md5::Md5;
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
    let mut fields = std::collections::BTreeMap::from([
        ("app_key", account.app_key.as_str()),
        ("method", "cainiao.waybill.logisticstrace.get"),
        ("format", "json"),
        ("session", account.session_key.reveal()),
        ("sign_method", "hmac"),
        ("timestamp", &timestamp),
        ("v", "2.0"),
        ("cp_code", &input.carrier_code),
        ("waybill_code", &input.waybill_code),
    ]);
    let mut signer = Hmac::<Md5>::new_from_slice(account.app_secret.reveal().as_bytes())
        .expect("HMAC accepts variable-length keys");
    for (key, value) in &fields {
        signer.update(key.as_bytes());
        signer.update(value.as_bytes());
    }
    let sign = format!("{:X}", signer.finalize().into_bytes());
    fields.insert("sign", &sign);
    let body = form_urlencoded::Serializer::new(String::new())
        .extend_pairs(fields)
        .finish();
    ProviderHttpRequest::new("POST", endpoint)
        .header(
            "Content-Type",
            "application/x-www-form-urlencoded; charset=utf-8",
        )
        .header("Accept", "application/json")
        .body(body.into_bytes())
}
