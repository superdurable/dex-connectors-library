// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::fields::Fields;
use dex_connectors_sdk::{
    FailureKind,
    providerhttp::{self, ProviderHttpError, ProviderHttpResponse},
};
use std::time::SystemTime;

pub(super) struct Reply {
    pub status: u16,
    pub delay: f64,
    pub body: Result<Vec<u8>, FailureKind>,
}
impl Reply {
    pub fn read(mut response: ProviderHttpResponse, limit: usize) -> Self {
        let status = response.status();
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        let body = if (200..300).contains(&status) || definite_refusal(status) {
            providerhttp::read_bounded_body(&mut response, limit).map_err(|error| match error {
                ProviderHttpError::BodyTooLarge(_) => FailureKind::ResponseTooLarge,
                _ => FailureKind::Transport,
            })
        } else {
            Ok(Vec::new())
        };
        Self {
            status,
            delay,
            body,
        }
    }
    pub fn readable_refusal(&self) -> bool {
        let Ok(bytes) = &self.body else {
            return false;
        };
        // A complete non-JSON refusal body cannot contain a WeCom acceptance envelope.
        decode_envelope(bytes, true).is_none_or(|(code, id)| code != Some(0) && id.is_empty())
    }
}
pub(super) fn definite_refusal(status: u16) -> bool {
    matches!(status, 400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422)
}
fn decode_envelope(bytes: &[u8], refusal: bool) -> Option<(Option<i64>, String)> {
    let fields: Fields = serde_json::from_str(&String::from_utf8_lossy(bytes)).ok()?;
    let mut code = None;
    let mut id = String::new();
    for (name, value) in fields.0 {
        if name.eq_ignore_ascii_case("errcode") {
            code = serde_json::from_str(value.get()).ok()?;
        } else if refusal && name.eq_ignore_ascii_case("msgid") && value.get() != "null" {
            id = serde_json::from_str(value.get()).ok()?;
        } else if !refusal && name.eq_ignore_ascii_case("errmsg") && value.get() != "null" {
            serde_json::from_str::<String>(value.get()).ok()?;
        }
    }
    Some((code, id))
}
pub(super) fn errcode(bytes: &[u8]) -> Option<i64> {
    decode_envelope(bytes, false)?.0
}
pub(super) fn provider_failure(code: i64) -> FailureKind {
    match code {
        -1 => FailureKind::Availability,
        45009 | 45033 => FailureKind::RateLimit,
        40001 | 40013 | 40014 | 41001 | 42001 => FailureKind::Authentication,
        60020 | 48002 | 301002 => FailureKind::Authorization,
        _ => FailureKind::ProviderRejection,
    }
}
