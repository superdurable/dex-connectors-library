// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, models::*, provider_fields::ChinazFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};

use std::{sync::Arc, time::SystemTime};

/// Read the indexed metadata for one public domain.
pub struct GetSiteTDKOperation(pub(crate) Arc<Client>);
impl Query for GetSiteTDKOperation {
    type Input = GetSiteTDKInput;
    type Output = SiteTDK;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetSiteTDK::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if !valid_domain(&input.domain) {
            return failed("defect", FailureKind::Validation, "Invalid site domain");
        }
        let token = match self.0.resolve_token(call) {
            Ok(token) => token,
            Err(msg) => return failed("defect", FailureKind::Authentication, msg),
        };
        let mut response = match self.0.send(&token, &input.domain) {
            Ok(response) => response,
            Err(kind) => return retry(kind, 0.0),
        };
        let status = response.status();
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        if status == 429 {
            return retry(FailureKind::RateLimit, delay);
        }
        if status == 408 || status >= 500 {
            return retry(FailureKind::Availability, delay);
        }
        let body = match providerhttp::read_bounded_body(&mut response, self.0.max_response_bytes) {
            Ok(body) => body,
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                return failed(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Site response exceeded byte limit",
                );
            }
            Err(_) => return retry(FailureKind::Availability, 0.0),
        };
        if status != 200 {
            return rejected(match status {
                401 => FailureKind::Authentication,
                403 => FailureKind::Authorization,
                400 | 404 => FailureKind::Validation,
                _ => FailureKind::ProviderRejection,
            });
        }
        let Some((state, site)) = decode(&body, &input.domain) else {
            return failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid site metadata",
            );
        };
        match state {
            1 => match site {
                None => failed(
                    "invalidResponse",
                    FailureKind::Protocol,
                    "Missing site result",
                ),
                Some(site)
                    if [
                        &site.domain,
                        &site.title,
                        &site.keywords,
                        &site.description,
                        &site.ip_address,
                    ]
                    .iter()
                    .any(|value| value.contains(token.reveal())) =>
                {
                    failed(
                        "defect",
                        FailureKind::Authentication,
                        "Provider returned the connection credential",
                    )
                }
                Some(site) => QueryAttempt::branch("found", site, Receipt::default(), None),
            },
            10025 => failed(
                "notFound",
                FailureKind::ProviderRejection,
                "Site metadata unavailable",
            ),
            10011 | 10012 | 10013 | 10026 => retry(FailureKind::RateLimit, delay),
            -1 | 10020 | 10024 | 10029 | 10034 => retry(FailureKind::Availability, delay),
            10001 | 10003 | 10004 | 10009 => rejected(FailureKind::Authentication),
            10002 | 10005 | 10008 | 10022 | 10027 | 10032 => rejected(FailureKind::Authorization),
            _ => rejected(FailureKind::ProviderRejection),
        }
    }
}
/// Bind the getSiteTDK query to its connection and branch targets.
pub fn new_get_site_tdk_step<I>(
    config: QueryStepConfig<I, GetSiteTDKOperation>,
) -> Result<QueryStep<I, GetSiteTDKOperation>, ValidationError> {
    if config.connection.provider != "chinaz" {
        return Err(ValidationError::new("Chinaz connection provider differs"));
    }
    QueryStep::new(config)
}

fn valid_domain(domain: &str) -> bool {
    (3..=253).contains(&domain.len())
        && domain.contains('.')
        && domain.split('.').all(|label| {
            (1..=63).contains(&label.len())
                && !label.starts_with('-')
                && !label.ends_with('-')
                && label
                    .bytes()
                    .all(|b| b.is_ascii_lowercase() || b.is_ascii_digit() || b == b'-')
        })
}
fn decode(body: &[u8], domain: &str) -> Option<(i64, Option<SiteTDK>)> {
    let root: ChinazFields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let state = root.optional("statecode").ok()??;
    let site = match root.optional::<ChinazFields>("result").ok()? {
        Some(fields) => Some(SiteTDK {
            domain: domain.to_owned(),
            title: fields.optional("title").ok()?.unwrap_or_default(),
            keywords: fields.optional("keywords").ok()?.unwrap_or_default(),
            description: fields.optional("description").ok()?.unwrap_or_default(),
            ip_address: fields.optional("ip").ok()?.unwrap_or_default(),
        }),
        None => None,
    };
    Some((state, site))
}
fn rejected(kind: FailureKind) -> QueryAttempt<SiteTDK> {
    failed("providerRejected", kind, "Provider rejected site query")
}
fn failed(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<SiteTDK> {
    QueryAttempt::branch(
        branch,
        SiteTDK::default(),
        Receipt::default(),
        Some(Failure::new(kind, "chinaz", "getSiteTDK", message)),
    )
}
fn retry(kind: FailureKind, delay: f64) -> QueryAttempt<SiteTDK> {
    QueryAttempt::retry(
        Failure::new(
            kind,
            "chinaz",
            "getSiteTDK",
            "Site metadata temporarily unavailable",
        ),
        delay,
    )
}
