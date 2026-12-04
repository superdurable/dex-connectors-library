// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// Search electricity policy cards.
pub struct SearchPoliciesOperation(pub(crate) Arc<Client>);
impl Query for SearchPoliciesOperation {
    type Input = SearchPoliciesInput;
    type Output = SearchPoliciesOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::SearchPolicies::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let failure = |kind, message| Failure::new(kind, "enlvon", "searchPolicies", message);
        let failed = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                SearchPoliciesOutput::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry =
            |kind, delay| QueryAttempt::retry(failure(kind, "Enlvon request failed"), delay);
        if input.query.is_empty() || input.query.len() > 1024 || !(0..=50).contains(&input.top_k) {
            return failed("defect", FailureKind::Validation, "Invalid search input");
        }
        let token = match self.0.token(call) {
            Ok(token) => token,
            Err(kind) => return failed("defect", kind, "Enlvon API key unavailable"),
        };
        let mut response = match self.0.lookup(input, token.reveal()) {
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
                    "Response exceeded configured limit",
                );
            }
            Err(_) => return retry(FailureKind::Availability, 0.0),
        };
        if status != 200 {
            return failed(
                "providerRejected",
                match status {
                    403 => FailureKind::Authentication,
                    401 => FailureKind::Authentication,
                    _ => FailureKind::ProviderRejection,
                },
                "Enlvon rejected the lookup",
            );
        }
        let Some((count, Some(policies))) = read_search_response(&body) else {
            return failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid policy response",
            );
        };
        if policies.len() > 50 || count != policies.len() as i64 {
            return failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid policy count",
            );
        }
        for policy in &policies {
            if policy.title.is_empty()
                || policy.title.len() > 2048
                || policy.date.len() > 128
                || policy.source.len() > 128
                || policy.original_url.len() > 4096
            {
                return failed(
                    "invalidResponse",
                    FailureKind::Protocol,
                    "Invalid policy metadata",
                );
            }
            if [
                &policy.title,
                &policy.date,
                &policy.source,
                &policy.original_url,
            ]
            .iter()
            .any(|f| f.contains(token.reveal()))
            {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "Provider returned the connection credential",
                );
            }
        }
        QueryAttempt::branch(
            "found",
            SearchPoliciesOutput { policies },
            Receipt::default(),
            None,
        )
    }
}
/// Bind the searchPolicies Query to the provider connection and its branch targets.
pub fn new_search_policies_step<Input>(
    config: QueryStepConfig<Input, SearchPoliciesOperation>,
) -> Result<QueryStep<Input, SearchPoliciesOperation>, ValidationError> {
    if config.connection.provider != "enlvon" {
        return Err(ValidationError::new("Enlvon provider differs"));
    }
    QueryStep::new(config)
}

fn read_search_response(body: &[u8]) -> Option<(i64, Option<Vec<PolicyCard>>)> {
    let wire: ProviderFields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let code = member::<i64>(&wire, "count").ok()??;
    let rows = member::<Vec<Option<ProviderFields>>>(&wire, "results").ok()?;
    let rows = match rows {
        None => None,
        Some(rows) => Some(
            rows.into_iter()
                .map(|row| {
                    let fields = row.unwrap_or_default();
                    Some(PolicyCard {
                        title: member(&fields, "标题").ok()?.unwrap_or_default(),
                        date: member(&fields, "日期").ok()?.unwrap_or_default(),
                        source: member(&fields, "来源").ok()?.unwrap_or_default(),
                        original_url: member(&fields, "原文链接").ok()?.unwrap_or_default(),
                    })
                })
                .collect::<Option<Vec<_>>>()?,
        ),
    };
    Some((code, rows))
}

fn member<T: serde::de::DeserializeOwned>(
    fields: &ProviderFields,
    name: &str,
) -> Result<Option<T>, serde_json::Error> {
    match fields.0.get(name) {
        Some(value) => serde_json::from_str(value.get()),
        None => Ok(None),
    }
}
