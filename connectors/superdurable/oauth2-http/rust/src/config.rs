// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::request::http_url;
use dex_connectors_sdk::ValidationError;
use dex_connectors_sdk::projectconfig::JsonObject;
use serde_json::{Value, json};
use std::{collections::BTreeMap, time::Duration};
use url::Url;

/// Ordinary settings for an OAuth 2.0 API connection.
#[derive(Clone, Default)]
pub struct Config {
    /// OAuth authorization endpoint for the host's consent flow.
    pub authorization_endpoint: String,
    /// OAuth token endpoint used for token rotation.
    pub token_endpoint: String,
    /// Scopes requested by the host.
    pub scopes: Vec<String>,
    /// Token endpoint client authentication. Blank selects client_secret_post.
    pub token_endpoint_auth_method: String,
    /// Base URL for all API requests. Absolute inputs must use its origin.
    pub api_base_url: String,
    /// Request and response body limit in bytes. Zero selects the 1 MiB manifest default.
    pub max_body_bytes: usize,
    /// Per-request timeout. Zero selects the 12 second manifest default.
    pub request_timeout: Duration,
}

pub(crate) struct ValidatedConfig {
    pub api_base: Url,
    pub max_body_bytes: usize,
    pub timeout: Duration,
    pub settings: BTreeMap<String, Value>,
}

impl Config {
    pub(crate) fn from_settings(settings: JsonObject) -> Result<Self, ValidationError> {
        let mut config = Config::default();
        let invalid = || ValidationError::new("Invalid OAuth HTTP connection setting");
        for (name, value) in settings {
            match name.as_str() {
                "authorizationEndpoint" => {
                    config.authorization_endpoint = value.as_str().ok_or_else(invalid)?.into()
                }
                "tokenEndpoint" => {
                    config.token_endpoint = value.as_str().ok_or_else(invalid)?.into()
                }
                "apiBaseUrl" => config.api_base_url = value.as_str().ok_or_else(invalid)?.into(),
                "scopes" => config.scopes = serde_json::from_value(value).map_err(|_| invalid())?,
                "tokenEndpointAuthMethod" => {
                    config.token_endpoint_auth_method = value.as_str().ok_or_else(invalid)?.into()
                }
                "requestTimeout" => {
                    config.request_timeout = project_timeout(&value).ok_or_else(invalid)?
                }
                "maxBodyBytes" => {
                    if value.as_str() != Some("") {
                        config.max_body_bytes = value
                            .as_u64()
                            .and_then(|limit| usize::try_from(limit).ok())
                            .ok_or_else(invalid)?;
                    }
                }
                _ => return Err(invalid()),
            }
        }
        Ok(config)
    }

    pub(crate) fn validate(self) -> Result<ValidatedConfig, ValidationError> {
        http_url(&self.authorization_endpoint)?;
        let token = http_url(&self.token_endpoint)?;
        let api_base = http_url(&self.api_base_url)?;
        if api_base.query().is_some() {
            return Err(ValidationError::new(
                "OAuth API base URL cannot contain a query",
            ));
        }
        if self.scopes.is_empty()
            || self
                .scopes
                .iter()
                .any(|scope| scope.is_empty() || scope.chars().any(char::is_whitespace))
        {
            return Err(ValidationError::new(
                "OAuth connection requires nonblank scopes",
            ));
        }
        let auth_method = match self.token_endpoint_auth_method.as_str() {
            "" | "client_secret_post" => "client_secret_post",
            "client_secret_basic" => "client_secret_basic",
            _ => {
                return Err(ValidationError::new(
                    "Invalid OAuth token endpoint client authentication",
                ));
            }
        };
        let max_body_bytes = if self.max_body_bytes == 0 {
            1 << 20
        } else {
            self.max_body_bytes
        };
        if max_body_bytes >= isize::MAX as usize {
            return Err(ValidationError::new(
                "OAuth HTTP body limit exceeds the supported byte range",
            ));
        }
        let timeout = if self.request_timeout.is_zero() {
            Duration::from_secs(12)
        } else {
            self.request_timeout
        };
        if timeout < Duration::from_secs(1) || timeout > Duration::from_secs(3600) {
            return Err(ValidationError::new(
                "OAuth HTTP request timeout must be between one second and one hour",
            ));
        }
        let settings = BTreeMap::from([
            ("tokenEndpoint".into(), json!(token.as_str())),
            ("scopes".into(), json!(self.scopes.join(" "))),
            ("tokenEndpointAuthMethod".into(), json!(auth_method)),
            ("requestTimeout".into(), json!(timeout.as_nanos() as u64)),
        ]);
        Ok(ValidatedConfig {
            api_base,
            max_body_bytes,
            timeout,
            settings,
        })
    }
}

fn project_timeout(value: &serde_json::Value) -> Option<Duration> {
    let nanoseconds = match value {
        serde_json::Value::String(text) => i64::try_from(parse_go_duration(text).ok()?).ok()?,
        _ => value.as_i64()?,
    };
    Some(Duration::from_nanos(u64::try_from(nanoseconds).ok()?))
}

fn parse_go_duration(value: &str) -> Result<i128, ValidationError> {
    let invalid = || ValidationError::new("OAuth HTTP request timeout is invalid");
    if value.is_empty() || matches!(value, "0" | "+0" | "-0") {
        return Ok(0);
    }
    let (sign, mut rest) = match value.strip_prefix('-') {
        Some(rest) => (-1, rest),
        None => (1, value.strip_prefix('+').unwrap_or(value)),
    };
    if rest.is_empty() {
        return Err(invalid());
    }
    let mut total: i128 = 0;
    while !rest.is_empty() {
        let number_end = rest
            .find(|character: char| !(character.is_ascii_digit() || character == '.'))
            .ok_or_else(invalid)?;
        let number = &rest[..number_end];
        let (whole, fraction) = number.split_once('.').unwrap_or((number, ""));
        if (whole.is_empty() && fraction.is_empty()) || fraction.contains('.') {
            return Err(invalid());
        }
        rest = &rest[number_end..];
        let units: [(&str, i128); 8] = [
            ("ns", 1),
            ("us", 1_000),
            ("µs", 1_000),
            ("μs", 1_000),
            ("ms", 1_000_000),
            ("s", 1_000_000_000),
            ("m", 60_000_000_000),
            ("h", 3_600_000_000_000),
        ];
        let (unit_text, unit) = units
            .iter()
            .find(|(name, _)| rest.starts_with(name))
            .copied()
            .ok_or_else(invalid)?;
        rest = &rest[unit_text.len()..];
        let whole_value: i128 = if whole.is_empty() {
            0
        } else {
            whole.parse().map_err(|_| invalid())?
        };
        total = total
            .checked_add(whole_value.checked_mul(unit).ok_or_else(invalid)?)
            .ok_or_else(invalid)?;
        if !fraction.is_empty() {
            let digits = fraction.len().min(30);
            let fraction_value: i128 = fraction[..digits].parse().map_err(|_| invalid())?;
            let scale = 10_i128
                .checked_pow(u32::try_from(digits).map_err(|_| invalid())?)
                .ok_or_else(invalid)?;
            total += fraction_value.checked_mul(unit).ok_or_else(invalid)? / scale;
        }
        if total > i128::from(i64::MAX) + 1 {
            return Err(invalid());
        }
    }
    let maximum = if sign < 0 {
        i128::from(i64::MAX) + 1
    } else {
        i128::from(i64::MAX)
    };
    if total > maximum {
        return Err(invalid());
    }
    Ok(sign * total)
}
