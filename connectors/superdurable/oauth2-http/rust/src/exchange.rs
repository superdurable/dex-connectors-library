// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::PROVIDER;
use base64::{Engine, engine::general_purpose::STANDARD};
use dex_connectors_sdk::providerhttp::{ResponseHeaders, parse_retry_after};
use dex_connectors_sdk::{Call, FailureKind, Receipt, Rfc3339NanoTimestamp};
use serde::{Deserialize, Serialize};
use std::time::SystemTime;

/// Bounded HTTP response whose body and metadata have been checked for credential material.
#[derive(Clone, Debug, Default, PartialEq, Eq, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SendRequestOutput {
    /// Provider HTTP status, or zero if no response arrived.
    pub status_code: u16,
    /// Short printable media type, when available.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub content_type: String,
    /// Body as redacted UTF-8 or Base64 text.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub body: String,
    /// The body needed Base64 because it was not UTF-8.
    #[serde(skip_serializing_if = "is_false")]
    pub body_is_base64: bool,
    /// The provider sent more than the configured byte limit.
    #[serde(skip_serializing_if = "is_false")]
    pub body_truncated: bool,
}

fn is_false(value: &bool) -> bool {
    !value
}

#[derive(Default)]
pub(crate) struct Exchange {
    pub status: u16,
    pub headers: ResponseHeaders,
    pub bytes: Vec<u8>,
    pub truncated: bool,
}

impl Exchange {
    pub(crate) fn output(&self, secrets: &[&str]) -> SendRequestOutput {
        let content_type = self
            .headers
            .get("Content-Type")
            .filter(|value| {
                value.len() <= 256
                    && value.bytes().all(|byte| (b' '..=b'~').contains(&byte))
                    && !contains_secret(value, secrets)
            })
            .unwrap_or_default()
            .to_owned();
        let body = if self.truncated {
            trim_utf8_tail(&self.bytes)
        } else {
            &self.bytes
        };
        let redacted = redact(body, secrets);
        let (body, body_is_base64) = match String::from_utf8(redacted) {
            Ok(text) => (text, false),
            Err(binary) => (STANDARD.encode(binary.into_bytes()), true),
        };
        SendRequestOutput {
            status_code: self.status,
            content_type,
            body,
            body_is_base64,
            body_truncated: self.truncated,
        }
    }

    pub(crate) fn receipt(&self, call: &Call<'_>, secrets: &[&str]) -> Receipt {
        let request_id = self.headers.get("X-Request-Id").unwrap_or_default().trim();
        let safe_id = request_id.len() <= 128
            && request_id
                .bytes()
                .all(|byte| byte.is_ascii_alphanumeric() || b"._:-".contains(&byte))
            && !contains_secret(request_id, secrets);
        Receipt {
            call_id: call.id.clone(),
            idempotency_key: call.idempotency_key.clone(),
            provider: PROVIDER.into(),
            provider_request_id: if safe_id {
                request_id.into()
            } else {
                String::new()
            },
            observed_at: Rfc3339NanoTimestamp::now_utc(),
            ..Receipt::default()
        }
    }

    pub(crate) fn retry_delay(&self) -> f64 {
        parse_retry_after(
            self.headers.get("Retry-After").unwrap_or_default(),
            SystemTime::now(),
        )
    }
}

pub(crate) fn is_definite_refusal(status: u16) -> bool {
    matches!(status, 400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422)
}

pub(crate) fn rejection_kind(status: u16) -> FailureKind {
    match status {
        401 => FailureKind::Authentication,
        403 => FailureKind::Authorization,
        404 | 410 => FailureKind::NotFound,
        409 => FailureKind::Conflict,
        400 | 422 => FailureKind::Validation,
        _ => FailureKind::ProviderRejection,
    }
}

fn contains_secret(value: &str, secrets: &[&str]) -> bool {
    secrets
        .iter()
        .any(|secret| !secret.is_empty() && value.contains(secret))
}

fn redact(body: &[u8], secrets: &[&str]) -> Vec<u8> {
    let mut secrets: Vec<&[u8]> = secrets
        .iter()
        .filter(|secret| !secret.is_empty())
        .map(|secret| secret.as_bytes())
        .collect();
    secrets.sort_unstable_by_key(|secret| std::cmp::Reverse(secret.len()));
    secrets.dedup();
    let mut result = Vec::with_capacity(body.len());
    let mut remaining = body;
    while let Some((byte, rest)) = remaining.split_first() {
        if let Some(secret) = secrets.iter().find(|secret| remaining.starts_with(secret)) {
            result.extend_from_slice(b"[REDACTED]");
            remaining = &remaining[secret.len()..];
        } else {
            result.push(*byte);
            remaining = rest;
        }
    }
    result
}

fn trim_utf8_tail(body: &[u8]) -> &[u8] {
    let mut end = body.len();
    for _ in 0..4 {
        if end == 0 {
            break;
        }
        let start = (end.saturating_sub(4)..end)
            .rev()
            .find(|&index| (body[index] & 0xc0) != 0x80)
            .unwrap_or(end - 1);
        if std::str::from_utf8(&body[start..end]).is_ok() {
            break;
        }
        end -= 1;
    }
    &body[..end]
}
