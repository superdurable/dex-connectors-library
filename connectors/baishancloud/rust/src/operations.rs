// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{
    Client, generated_definitions, models::*, provider_fields::BalanceFields as DomainFields,
};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// Read metadata for one CDN domain.
pub struct DescribeDomainOperation(pub(crate) Arc<Client>);

impl Query for DescribeDomainOperation {
    type Input = DescribeDomainInput;
    type Output = DomainDetail;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::DescribeDomain::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let domain = input.domain.trim().to_lowercase();
        if domain.len() > 253 || !domain.contains('.') || !domain.split('.').all(valid_label) {
            return failed(
                "defect",
                FailureKind::Validation,
                "BaishanCloud domain name is invalid",
            );
        }
        let credentials = match self.0.credentials.resolve(call) {
            Ok(credentials) if valid_credential(credentials.reveal()) => credentials,
            _ => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "BaishanCloud token is unavailable or invalid",
                );
            }
        };
        let query = providerhttp::encode_query_values(&std::collections::BTreeMap::from([
            ("domains".to_owned(), vec![domain.clone()]),
            ("token".to_owned(), vec![credentials.reveal().to_owned()]),
        ]));
        let url = format!("{}/v2/domain?{query}", self.0.base_url);
        let request =
            providerhttp::ProviderHttpRequest::new("GET", url).header("Accept", "application/json");
        let mut response = match self.0.http.send_traced(&request) {
            Ok(v) => v,
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "BaishanCloud domain request failed",
                    0.0,
                );
            }
        };
        let mut delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        if delay == 0.0 {
            delay = providerhttp::parse_retry_after(
                response.headers().get("X-Retry-After").unwrap_or(""),
                SystemTime::now(),
            );
        }
        let status = response.status();
        if matches!(status, 408 | 429 | 500..) {
            return if status == 429 {
                retry(
                    FailureKind::RateLimit,
                    "BaishanCloud rate limited the request",
                    delay,
                )
            } else {
                retry(
                    FailureKind::Availability,
                    "BaishanCloud is temporarily unavailable",
                    delay,
                )
            };
        }
        let body = match providerhttp::read_bounded_body(&mut response, self.0.max_response_bytes) {
            Ok(body) => body,
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                return failed(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "BaishanCloud response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "BaishanCloud response was interrupted",
                    0.0,
                );
            }
        };
        if status != 200 {
            let kind = match status {
                401 => FailureKind::Authentication,
                403 => FailureKind::Authorization,
                400 | 404 => FailureKind::Validation,
                _ => FailureKind::ProviderRejection,
            };
            return failed(
                "providerRejected",
                kind,
                &format!("BaishanCloud rejected the query with HTTP {status}"),
            );
        }
        decode_domain(&body, &domain).unwrap_or_else(|| {
            failed(
                "invalidResponse",
                FailureKind::Protocol,
                "BaishanCloud returned an invalid domain response",
            )
        })
    }
}
/// Bind the domain detail query to its manifest retry defaults and application branches.
pub fn new_describe_domain_step<I>(
    config: QueryStepConfig<I, DescribeDomainOperation>,
) -> Result<QueryStep<I, DescribeDomainOperation>, ValidationError> {
    if config.connection.provider != "baishancloud" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}
fn decode_domain(body: &[u8], domain: &str) -> Option<QueryAttempt<DomainDetail>> {
    let wire: DomainFields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let code: i64 = wire.optional("code").ok()??;
    let rows: Option<Vec<Option<DomainFields>>> = wire.optional("data").ok()?;
    let mut details = Vec::new();
    if let Some(rows) = &rows {
        for row in rows {
            let empty = DomainFields::default();
            let row = row.as_ref().unwrap_or(&empty);
            details.push(DomainDetail {
                id: row.optional("id").ok()?.unwrap_or_default(),
                domain: row.optional("domain").ok()?.unwrap_or_default(),
                r#type: row.optional("type").ok()?.unwrap_or_default(),
                status: row.optional("status").ok()?.unwrap_or_default(),
                cname: row.optional("cname").ok()?.unwrap_or_default(),
            });
        }
    }
    if code != 0 {
        return Some(failed(
            "providerRejected",
            FailureKind::ProviderRejection,
            &format!("BaishanCloud rejected the query with code {code}"),
        ));
    }
    rows?;
    if details.is_empty() {
        return Some(failed(
            "notFound",
            FailureKind::NotFound,
            "BaishanCloud domain was not found",
        ));
    }
    if details.len() > 1 {
        return None;
    }
    let detail = details.pop()?;
    if detail.id.is_empty()
        || !detail.domain.eq_ignore_ascii_case(domain)
        || detail.r#type.is_empty()
        || detail.status.is_empty()
        || detail.cname.is_empty()
    {
        return None;
    }
    Some(QueryAttempt::branch(
        "found",
        detail,
        Receipt::default(),
        None,
    ))
}
fn valid_label(label: &str) -> bool {
    let bytes = label.as_bytes();
    bytes.first().is_some_and(u8::is_ascii_alphanumeric)
        && bytes.last().is_some_and(u8::is_ascii_alphanumeric)
        && bytes
            .iter()
            .all(|byte| byte.is_ascii_alphanumeric() || *byte == b'-')
}
fn valid_credential(value: &str) -> bool {
    (1..=512).contains(&value.len()) && value.bytes().all(|byte| (33..=126).contains(&byte))
}
fn failed(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<DomainDetail> {
    QueryAttempt::branch(
        branch,
        DomainDetail::default(),
        Receipt::default(),
        Some(Failure::new(
            kind,
            "baishancloud",
            "describeDomain",
            message,
        )),
    )
}
fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<DomainDetail> {
    QueryAttempt::retry(
        Failure::new(kind, "baishancloud", "describeDomain", message),
        delay,
    )
}
