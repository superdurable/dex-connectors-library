// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// Read the application tag names in provider order.
pub struct ListApplicationTagsOperation(pub(crate) Arc<Client>);
impl Query for ListApplicationTagsOperation {
    type Input = ListApplicationTagsInput;
    type Output = ApplicationTags;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListApplicationTags::definition()
    }
    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        let failure = |kind, message| Failure::new(kind, "jiguang", "listApplicationTags", message);
        let failed = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                ApplicationTags::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry =
            |kind, delay| QueryAttempt::retry(failure(kind, "Jiguang request failed"), delay);
        let path = "/v3/tags/";
        let mut response = match self.0.send(call, path) {
            Ok(response) => response,
            Err(FailureKind::Authentication) => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "Connection credentials unavailable",
                );
            }
            Err(kind) => return retry(kind, 0.0),
        };
        let status = response.status();
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        let delay = if status == 429 && delay == 0.0 {
            response
                .headers()
                .get("X-Rate-Limit-Reset")
                .and_then(|v| v.parse::<i64>().ok())
                .filter(|v| (1..=3600).contains(v))
                .unwrap_or(0) as f64
        } else {
            delay
        };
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
            Err(_) => return retry(FailureKind::Transport, 0.0),
        };
        if status != 200 {
            return failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "JPush rejected the request",
            );
        }
        match decode(&body) {
            Some(output) => QueryAttempt::branch("listed", output, Receipt::default(), None),
            None => failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid provider response",
            ),
        }
    }
}
/// Bind the listApplicationTags Query to the provider connection and its branch targets.
pub fn new_list_application_tags_step<Input>(
    config: QueryStepConfig<Input, ListApplicationTagsOperation>,
) -> Result<QueryStep<Input, ListApplicationTagsOperation>, ValidationError> {
    if config.connection.provider != "jiguang" {
        return Err(ValidationError::new("Jiguang provider differs"));
    }
    QueryStep::new(config)
}

fn decode(body: &[u8]) -> Option<ApplicationTags> {
    let wire: ProviderFields = serde_json::from_slice(body).ok()?;
    let raw = wire.0.get("tags")?;
    let tags = serde_json::from_str::<Option<Vec<String>>>(raw.get())
        .ok()?
        .unwrap_or_default();
    if tags.len() > 1000 || tags.iter().any(|s| s.is_empty() || s.len() > 40) {
        return None;
    }
    Some(ApplicationTags { tags })
}
