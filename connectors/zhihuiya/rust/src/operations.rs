// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{
    Client, generated_definitions, models::*, provider_fields::BalanceFields as PatentFields,
};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// Read the USD valuation and five scores for one patent.
pub struct GetPatentValuationOperation(pub(crate) Arc<Client>);

impl Query for GetPatentValuationOperation {
    type Input = GetPatentValuationInput;
    type Output = GetPatentValuationOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetPatentValuation::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let number = &input.publication_number;
        if !(7..=26).contains(&number.len())
            || !number.as_bytes()[..2].iter().all(u8::is_ascii_uppercase)
            || !number
                .bytes()
                .all(|b| b.is_ascii_uppercase() || b.is_ascii_digit())
        {
            return failed(
                "defect",
                FailureKind::Validation,
                "Zhihuiya requires a valid patent publication number",
            );
        }
        let credentials = match self.0.credentials.resolve(call) {
            Ok(credentials) if valid_credential(credentials.reveal(), 1024) => credentials,
            _ => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "Zhihuiya API key is unavailable or invalid",
                );
            }
        };
        let url = format!(
            "https://connect.zhihuiya.com/patent-valuation-data/patent_valuation?patent_number={number}"
        );
        let authorization = format!("Bearer {}", credentials.reveal());
        let request = providerhttp::ProviderHttpRequest::new("GET", url)
            .header("Accept", "application/json")
            .header("Authorization", authorization);
        let mut response = match self.0.http.send_traced(&request) {
            Ok(v) => v,
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "Zhihuiya valuation request failed",
                    0.0,
                );
            }
        };
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        let status = response.status();
        match status {
            408 | 429 | 500.. => {
                return if status == 429 {
                    retry(
                        FailureKind::RateLimit,
                        "Zhihuiya rate limited the request",
                        delay,
                    )
                } else {
                    retry(
                        FailureKind::Availability,
                        "Zhihuiya valuation service is temporarily unavailable",
                        delay,
                    )
                };
            }
            404 => {
                return failed(
                    "noData",
                    FailureKind::NotFound,
                    "Zhihuiya did not find the valuation",
                );
            }
            200 => {}
            _ => {
                let kind = match status {
                    401 => FailureKind::Authentication,
                    403 => FailureKind::Authorization,
                    _ => FailureKind::ProviderRejection,
                };
                return failed(
                    "providerRejected",
                    kind,
                    &format!("Zhihuiya rejected valuation request with HTTP {status}"),
                );
            }
        }
        let body = match providerhttp::read_bounded_body(&mut response, self.0.max_response_bytes) {
            Ok(body) => body,
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                return failed(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Zhihuiya response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "Zhihuiya response was interrupted",
                    0.0,
                );
            }
        };
        decode_valuation(&body, number, delay).unwrap_or_else(|| {
            failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid Zhihuiya patent valuation",
            )
        })
    }
}
/// Bind the patent valuation query to its manifest retry defaults and application branches.
pub fn new_get_patent_valuation_step<I>(
    config: QueryStepConfig<I, GetPatentValuationOperation>,
) -> Result<QueryStep<I, GetPatentValuationOperation>, ValidationError> {
    if config.connection.provider != "zhihuiya" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}
fn decode_valuation(
    body: &[u8],
    number: &str,
    delay: f64,
) -> Option<QueryAttempt<GetPatentValuationOutput>> {
    let wire: PatentFields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let status: bool = wire.optional("status").ok()??;
    let code: i64 = wire.optional("error_code").ok()??;
    let rows: Vec<Option<PatentFields>> = wire.optional("data").ok()?.unwrap_or_default();
    let mut values = Vec::with_capacity(rows.len());
    for row in rows {
        values.push(read_patent(row.unwrap_or_default()).ok()?);
    }
    if !status || code != 0 {
        return Some(match code {
            67200000..=67200002 => retry(
                FailureKind::RateLimit,
                "Zhihuiya rate limited the request",
                delay,
            ),
            68300005 | 68300008 | 67200100 => retry(
                FailureKind::Availability,
                "Zhihuiya service temporarily unavailable",
                delay,
            ),
            _ => failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "Zhihuiya rejected the valuation request",
            ),
        });
    }
    if values.is_empty() {
        return Some(failed(
            "noData",
            FailureKind::NotFound,
            "No matching valuation",
        ));
    }
    if values.len() != 1 {
        return None;
    }
    let value = values.pop()??;
    if value.publication_number != number || value.patent_id.is_empty() {
        return None;
    }
    Some(QueryAttempt::branch(
        "found",
        value,
        Receipt::default(),
        None,
    ))
}

fn read_patent(row: PatentFields) -> Result<Option<GetPatentValuationOutput>, serde_json::Error> {
    let publication_number = row.optional("pn")?.unwrap_or_default();
    let patent_id = row.optional("patent_id")?.unwrap_or_default();
    let Some(scores) = row.optional::<PatentFields>("patsnap_patent_valuation")? else {
        return Ok(None);
    };
    Ok(Some(GetPatentValuationOutput {
        publication_number,
        patent_id,
        patent_value_usd: scores.optional("patent_value")?.unwrap_or_default(),
        legal_score: scores.optional("patsnap_legal")?.unwrap_or_default(),
        market_score: scores.optional("patsnap_market")?.unwrap_or_default(),
        economy_score: scores.optional("patsnap_economy")?.unwrap_or_default(),
        strategic_score: scores.optional("patsnap_strategic")?.unwrap_or_default(),
        technology_score: scores.optional("patsnap_technology")?.unwrap_or_default(),
    }))
}

fn valid_credential(value: &str, limit: usize) -> bool {
    value.starts_with("sk-")
        && value.len() <= limit
        && value.bytes().all(|byte| (33..=126).contains(&byte))
}
fn failed(
    branch: &str,
    kind: FailureKind,
    message: &str,
) -> QueryAttempt<GetPatentValuationOutput> {
    QueryAttempt::branch(
        branch,
        GetPatentValuationOutput::default(),
        Receipt::default(),
        Some(Failure::new(
            kind,
            "zhihuiya",
            "getPatentValuation",
            message,
        )),
    )
}
fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<GetPatentValuationOutput> {
    QueryAttempt::retry(
        Failure::new(kind, "zhihuiya", "getPatentValuation", message),
        delay,
    )
}
