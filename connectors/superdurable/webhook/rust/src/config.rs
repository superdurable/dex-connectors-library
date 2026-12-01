// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connectors_sdk::ValidationError;
use serde::Deserialize;

/// Shared connection settings for incoming authentication and outgoing signed event delivery.
#[derive(Default, Clone, Deserialize)]
#[serde(rename_all = "camelCase", default, deny_unknown_fields)]
pub struct Config {
    /// Incoming authentication scheme, default hmacSha256.
    pub verification: String,
    /// Incoming HMAC signature header name.
    pub signature_header: String,
    /// Literal prefix removed before decoding the incoming HMAC.
    pub signature_prefix: String,
    /// Incoming HMAC encoding, hex or base64.
    pub signature_encoding: String,
    /// Maximum deviation from a signed event timestamp, in seconds.
    pub timestamp_tolerance_seconds: u64,
    /// Incoming shared-token header.
    pub token_header: String,
    /// Optional incoming delivery identifier header.
    pub event_id_header: String,
    /// Optional RFC 6901 pointer to an incoming event ID.
    pub event_id_pointer: String,
    /// Maximum payload bytes; zero defaults to one MiB.
    pub max_body_bytes: usize,
    /// Incoming headers permitted in the Flow payload.
    pub forwarded_headers: Vec<String>,
    /// Absolute HTTPS receiver URL. A blank URL disables outgoing delivery.
    pub delivery_url: String,
}
impl Config {
    pub(super) fn apply_defaults_and_validate(&mut self) -> Result<(), ValidationError> {
        if self.max_body_bytes == 0 {
            self.max_body_bytes = 1 << 20;
        }
        if self.verification.is_empty() {
            self.verification = "hmacSha256".into();
        }
        if self.signature_encoding.is_empty() {
            self.signature_encoding = "hex".into();
        }
        if self.signature_header.is_empty() {
            self.signature_header = "X-Signature-256".into();
        }
        if self.token_header.is_empty() {
            self.token_header = "X-Webhook-Token".into();
        }
        if self.timestamp_tolerance_seconds == 0 {
            self.timestamp_tolerance_seconds = 300;
        }
        if !matches!(
            self.verification.as_str(),
            "hmacSha256" | "sharedToken" | "standardWebhooks"
        ) || !matches!(self.signature_encoding.as_str(), "hex" | "base64")
            || self
                .signature_prefix
                .chars()
                .any(|c| c < ' ' || c == '\x7f')
        {
            return Err(ValidationError::new(
                "Invalid webhook verification settings",
            ));
        }
        for name in [&mut self.signature_header, &mut self.token_header] {
            *name = header_name(name)?;
        }
        if !self.event_id_header.is_empty() {
            self.event_id_header = header_name(&self.event_id_header)?;
        }
        if !self.event_id_pointer.is_empty() {
            let mut chars = self.event_id_pointer.chars();
            if chars.next() != Some('/') {
                return Err(ValidationError::new(
                    "Webhook event ID pointer must start with /",
                ));
            }
            while let Some(ch) = chars.next() {
                if ch == '~' && !matches!(chars.next(), Some('0' | '1')) {
                    return Err(ValidationError::new(
                        "Invalid webhook event ID pointer escape",
                    ));
                }
            }
        }
        for name in &mut self.forwarded_headers {
            *name = header_name(name)?;
            if [
                "authorization",
                "proxy-authorization",
                "cookie",
                "set-cookie",
                "webhook-signature",
                &self.signature_header,
                &self.token_header,
            ]
            .iter()
            .any(|secret| name.eq_ignore_ascii_case(secret))
            {
                return Err(ValidationError::new(
                    "Credential headers cannot be forwarded",
                ));
            }
        }
        if self.delivery_url.is_empty() {
            return Ok(());
        }
        let invalid = || {
            ValidationError::new(
                "Webhook delivery URL must be absolute HTTPS without credentials or a fragment",
            )
        };
        let url = url::Url::parse(&self.delivery_url).map_err(|_| invalid())?;
        let authority = self
            .delivery_url
            .split_once("://")
            .map(|(_, tail)| tail.split(['/', '?', '#']).next().unwrap_or(""))
            .ok_or_else(invalid)?;
        if !self
            .delivery_url
            .bytes()
            .all(|b| b.is_ascii_graphic() && b != b'\\')
            || authority.is_empty()
            || authority.contains('@')
            || url.scheme() != "https"
            || url.host_str().is_none()
            || url.fragment().is_some()
        {
            return Err(invalid());
        }
        Ok(())
    }
}
fn header_name(value: &str) -> Result<String, ValidationError> {
    let value = value.trim();
    if value.is_empty()
        || !value
            .bytes()
            .all(|b| b.is_ascii_alphanumeric() || b"!#$%&'*+-.^_`|~".contains(&b))
    {
        return Err(ValidationError::new("Invalid webhook header name"));
    }
    Ok(value.to_owned())
}
