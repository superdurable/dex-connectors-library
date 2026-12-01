// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connectors_sdk::{
    CredentialProvider, SecretString, ValidationError,
    projectconfig::{ConnectionKey, LoadedProject, ProjectCredentialProvider},
    providerhttp,
};
use serde_json::Value;
use std::{
    sync::{Arc, LazyLock},
    time::Duration,
};

/// Lambda API root, Region, and transport limits.
#[derive(Default)]
pub struct Config {
    /// AWS Region, defaulting to us-east-1.
    pub region: String,
    /// Optional compatible endpoint. Blank uses the regional Lambda HTTPS endpoint.
    pub endpoint: String,
    /// Request timeout. Zero selects 15 seconds.
    pub timeout: Duration,
    /// Maximum response body bytes. Zero selects 2 MiB.
    pub max_response_bytes: usize,
}

impl Config {
    pub(crate) fn region(&self) -> &str {
        if self.region.is_empty() {
            "us-east-1"
        } else {
            &self.region
        }
    }
    pub(crate) fn endpoint(&self) -> Result<String, ValidationError> {
        static REGION: LazyLock<regex::Regex> = LazyLock::new(|| {
            regex::Regex::new(r"^[a-z]{2}(?:-gov)?-[a-z]+-[0-9]+$").expect("Lambda Region regex")
        });
        if !REGION.is_match(self.region()) {
            return Err(ValidationError::new("Lambda Region is invalid"));
        }
        let endpoint = if self.endpoint.is_empty() {
            format!("https://lambda.{}.amazonaws.com", self.region())
        } else {
            self.endpoint.clone()
        };
        Ok(providerhttp::validate_base_url(&endpoint)?
            .trim_end_matches('/')
            .into())
    }
}

/// Private AWS credentials for signing Lambda requests.
#[derive(Clone)]
pub struct Credentials {
    access_key: SecretString,
    secret_key: SecretString,
    session_token: Option<SecretString>,
}

impl Credentials {
    /// Bind an access key pair and optional AWS session token.
    pub fn new(
        access_key: SecretString,
        secret_key: SecretString,
        session_token: Option<SecretString>,
    ) -> Self {
        Self {
            access_key,
            secret_key,
            session_token,
        }
    }

    pub(crate) fn values(&self) -> [&str; 3] {
        [
            self.access_key.reveal(),
            self.secret_key.reveal(),
            self.session_token.as_ref().map_or("", SecretString::reveal),
        ]
    }

    pub(crate) fn includes_secret(&self, value: &str) -> bool {
        self.values()
            .iter()
            .any(|secret| !secret.is_empty() && value.contains(secret))
    }
}

type ProjectBinding = (Config, Arc<dyn CredentialProvider<Credentials>>);

pub(crate) fn project_connection(
    project: &LoadedProject,
    name: &str,
) -> Result<ProjectBinding, Box<dyn std::error::Error>> {
    let key = ConnectionKey::new("amazon-lambda", name);
    let entry = project
        .connection_configuration(&key)
        .ok_or("Lambda connection is missing")?;
    if entry.provider != "amazon-lambda" {
        return Err("Lambda connection provider differs".into());
    }
    let mut config = Config::default();
    for (name, value) in entry.configuration.to_json_object()? {
        if value.as_str() == Some("") {
            continue;
        }
        match name.as_str() {
            "region" => config.region = value.as_str().ok_or("invalid Lambda Region")?.into(),
            "endpoint" => config.endpoint = value.as_str().ok_or("invalid Lambda endpoint")?.into(),
            "timeout" => {
                config.timeout = project_timeout(&value).ok_or("invalid Lambda timeout")?
            }
            "maxResponseBytes" => {
                config.max_response_bytes = value
                    .as_u64()
                    .and_then(|limit| usize::try_from(limit).ok())
                    .ok_or("invalid Lambda response limit")?
            }
            _ => return Err("unknown Lambda configuration field".into()),
        }
    }
    let source = ProjectCredentialProvider::new(
        project.connections().clone(),
        key,
        Arc::new(|fields| {
            for (key, value) in fields {
                if !matches!(
                    key.as_str(),
                    "access_key_id" | "secret_access_key" | "session_token"
                ) || !(value.is_string() || value.is_null())
                {
                    return Err("invalid Lambda credentials".into());
                }
            }
            let required = |name: &str| {
                fields
                    .get(name)
                    .and_then(Value::as_str)
                    .filter(|value| !value.is_empty())
                    .map(SecretString::new)
                    .ok_or("missing Lambda credentials")
            };
            Ok(Credentials::new(
                required("access_key_id")?,
                required("secret_access_key")?,
                fields
                    .get("session_token")
                    .and_then(Value::as_str)
                    .map(SecretString::new),
            ))
        }),
        None,
    )?;
    Ok((config, Arc::new(source)))
}

fn project_timeout(value: &serde_json::Value) -> Option<Duration> {
    let nanoseconds = match value {
        serde_json::Value::String(text) => i64::try_from(parse_go_duration(text).ok()?).ok()?,
        _ => value.as_i64()?,
    };
    Some(Duration::from_nanos(u64::try_from(nanoseconds).ok()?))
}

fn parse_go_duration(value: &str) -> Result<i128, ValidationError> {
    let invalid = || ValidationError::new("Lambda timeout is invalid");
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
