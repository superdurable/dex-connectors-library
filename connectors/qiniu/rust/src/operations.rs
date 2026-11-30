// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, models::*};
use base64::{Engine, engine::general_purpose::URL_SAFE};
use chrono::{DateTime, Utc};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use hmac::{Hmac, Mac};
use sha1::Sha1;
use std::{sync::Arc, time::SystemTime};

/// Query the provider for the bucket list.
pub struct ListBucketsOperation {
    client: Arc<Client>,
    clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
}
impl ListBucketsOperation {
    /// Bind a clock used for signing each provider request.
    pub fn with_clock(
        client: Arc<Client>,
        clock: impl Fn() -> SystemTime + Send + Sync + 'static,
    ) -> Self {
        Self {
            client,
            clock: Arc::new(clock),
        }
    }
    fn fetch(
        &self,
        request: providerhttp::ProviderHttpRequest,
    ) -> Result<Vec<u8>, Box<QueryAttempt<ListBucketsOutput>>> {
        let mut response = self.client.http.send_traced(&request).map_err(|_| {
            Box::new(retry(
                FailureKind::Availability,
                "Provider request failed",
                0.0,
            ))
        })?;
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        let status = response.status();
        match status {
            429 => {
                return Err(Box::new(retry(
                    FailureKind::RateLimit,
                    "Provider rate limit",
                    delay,
                )));
            }
            408 | 500.. => {
                return Err(Box::new(retry(
                    FailureKind::Availability,
                    "Provider unavailable",
                    delay,
                )));
            }
            _ => {}
        }
        if status != 200 {
            let kind = match status {
                401 => FailureKind::Authentication,
                403 => FailureKind::Authorization,
                _ => FailureKind::ProviderRejection,
            };
            return Err(Box::new(failed(
                "providerRejected",
                kind,
                &format!("Qiniu rejected the request with HTTP {status}"),
            )));
        }
        let body = providerhttp::read_bounded_body(&mut response, self.client.max_response_bytes)
            .map_err(|error| {
            Box::new(match error {
                providerhttp::ProviderHttpError::BodyTooLarge(_) => failed(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Qiniu response exceeded the configured limit",
                ),
                _ => retry(
                    FailureKind::Availability,
                    "Qiniu response was interrupted",
                    0.0,
                ),
            })
        })?;
        Ok(body)
    }
}
impl Query for ListBucketsOperation {
    type Input = ListBucketsInput;
    type Output = ListBucketsOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListBuckets::definition()
    }
    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        let credentials = match self.client.credentials.resolve(call) {
            Ok(credentials)
                if valid_key(credentials.access_key.reveal())
                    && valid_key(credentials.secret_key.reveal()) =>
            {
                credentials
            }
            _ => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "Connection credentials are unavailable or invalid",
                );
            }
        };
        let date = DateTime::<Utc>::from((self.clock)())
            .format("%Y%m%dT%H%M%SZ")
            .to_string();
        let canonical = format!(
            "GET {}\nHost: {}\nX-Qiniu-Date: {date}\n\n",
            self.client.signing_target, self.client.signing_host
        );
        let mut signer = Hmac::<Sha1>::new_from_slice(credentials.secret_key.reveal().as_bytes())
            .expect("HMAC accepts any key length");
        signer.update(canonical.as_bytes());
        let signature = URL_SAFE.encode(signer.finalize().into_bytes());
        let request = providerhttp::ProviderHttpRequest::new("GET", &self.client.buckets_url)
            .header("Accept", "application/json")
            .header("X-Qiniu-Date", date)
            .header(
                "Authorization",
                format!("Qiniu {}:{signature}", credentials.access_key.reveal()),
            );
        let body = match self.fetch(request) {
            Ok(body) => body,
            Err(outcome) => return *outcome,
        };
        let text = String::from_utf8_lossy(&body);
        let decoded = replace_unpaired_surrogates(&text);
        match serde_json::from_str::<Vec<String>>(&decoded) {
            Ok(buckets)
                if buckets
                    .iter()
                    .all(|name| !name.is_empty() && name.len() <= 255) =>
            {
                QueryAttempt::branch(
                    "listed",
                    ListBucketsOutput { buckets },
                    Receipt::default(),
                    None,
                )
            }
            _ => invalid(),
        }
    }
}
fn valid_key(value: &str) -> bool {
    (1..=256).contains(&value.len())
        && value
            .bytes()
            .all(|byte| byte.is_ascii_graphic() && byte != b':')
}
fn invalid() -> QueryAttempt<ListBucketsOutput> {
    failed(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid provider response",
    )
}
/// Bind the bucket list query to its manifest retry defaults and application branches.
pub fn new_list_buckets_step<I>(
    config: QueryStepConfig<I, ListBucketsOperation>,
) -> Result<QueryStep<I, ListBucketsOperation>, ValidationError> {
    if config.connection.provider != "qiniu" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}
fn failed(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<ListBucketsOutput> {
    QueryAttempt::branch(
        branch,
        ListBucketsOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, "qiniu", "listBuckets", message)),
    )
}
fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<ListBucketsOutput> {
    QueryAttempt::retry(Failure::new(kind, "qiniu", "listBuckets", message), delay)
}

fn replace_unpaired_surrogates(source: &str) -> std::borrow::Cow<'_, str> {
    if !source.contains("\\u") {
        return source.into();
    }
    let mut output = String::with_capacity(source.len());
    let mut remaining = source;
    while let Some((before, after)) = remaining.split_once('\\') {
        output.push_str(before);
        let Some(escaped) = after.chars().next() else {
            output.push('\\');
            remaining = "";
            break;
        };
        let unit = |s: &str| {
            s.strip_prefix('u')?
                .get(..4)
                .and_then(|v| u16::from_str_radix(v, 16).ok())
        };
        if let Some(first) = unit(after).filter(|n| (0xd800..=0xdfff).contains(n)) {
            if first <= 0xdbff
                && after[5..]
                    .strip_prefix('\\')
                    .and_then(unit)
                    .is_some_and(|n| (0xdc00..=0xdfff).contains(&n))
            {
                output.push('\\');
                output.push_str(&after[..11]);
                remaining = &after[11..];
            } else {
                output.push('\u{fffd}');
                remaining = &after[5..];
            }
        } else {
            output.push('\\');
            output.push(escaped);
            remaining = &after[escaped.len_utf8()..];
        }
    }
    output.push_str(remaining);
    output.into()
}
