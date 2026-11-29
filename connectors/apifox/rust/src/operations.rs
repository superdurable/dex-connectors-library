// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// Summarize a project’s exported OpenAPI definition.
pub struct GetProjectAPISummaryOperation(pub(crate) Arc<Client>);
impl Query for GetProjectAPISummaryOperation {
    type Input = GetProjectAPISummaryInput;
    type Output = GetProjectAPISummaryOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetProjectAPISummary::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let failure = |kind, message| Failure::new(kind, "apifox", "getProjectAPISummary", message);
        let failed = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                GetProjectAPISummaryOutput::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry =
            |kind, delay| QueryAttempt::retry(failure(kind, "Apifox request failed"), delay);
        if input.project_id.is_empty()
            || input.project_id.len() > 20
            || input.project_id.starts_with('0')
            || !input.project_id.bytes().all(|digit| digit.is_ascii_digit())
        {
            return failed(
                "defect",
                FailureKind::Validation,
                "Invalid Apifox project ID",
            );
        }
        let token = match self.0.access_token(call) {
            Ok(token) => token,
            Err(kind) => return failed("defect", kind, "Apifox access token unavailable"),
        };
        let mut response = match self.0.export(&input.project_id, token.reveal()) {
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
        if status != 200 {
            return failed(
                "providerRejected",
                match status {
                    403 => FailureKind::Authorization,
                    401 => FailureKind::Authentication,
                    _ => FailureKind::ProviderRejection,
                },
                "Apifox rejected the lookup",
            );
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
        match decode_summary(&body, token.reveal()) {
            Some(output) => QueryAttempt::branch("found", output, Receipt::default(), None),
            None => failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid provider response",
            ),
        }
    }
}
/// Bind the getProjectAPISummary Query to the provider connection and its branch targets.
pub fn new_get_project_api_summary_step<Input>(
    config: QueryStepConfig<Input, GetProjectAPISummaryOperation>,
) -> Result<QueryStep<Input, GetProjectAPISummaryOperation>, ValidationError> {
    if config.connection.provider != "apifox" {
        return Err(ValidationError::new("Apifox provider differs"));
    }
    QueryStep::new(config)
}

fn decode_summary(body: &[u8], token: &str) -> Option<GetProjectAPISummaryOutput> {
    use serde_json::value::RawValue;
    use std::collections::BTreeMap;
    let fields: ProviderFields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let openapi: String = serde_json::from_str(fields.0.get("openapi")?.get()).ok()?;
    let info: ProviderFields = serde_json::from_str(fields.0.get("info")?.get()).ok()?;
    let title: String = serde_json::from_str(info.0.get("title")?.get()).ok()?;
    let version: String = serde_json::from_str(info.0.get("version")?.get()).ok()?;
    let label = format!("{title}{version}");
    if !openapi.starts_with("3.1")
        || title.is_empty()
        || title.len() > 256
        || version.is_empty()
        || version.len() > 64
        || label.contains(['\r', '\n', '\0'])
        || label.contains(token)
    {
        return None;
    }
    type Methods<'a> = BTreeMap<String, &'a RawValue>;
    let paths: BTreeMap<String, Option<Methods<'_>>> =
        serde_json::from_str(fields.0.get("paths")?.get()).ok()?;
    let endpoint_count = paths
        .into_values()
        .flatten()
        .flat_map(|methods| methods.into_keys())
        .filter(|method| {
            matches!(
                method.to_ascii_lowercase().as_str(),
                "get" | "post" | "put" | "patch" | "delete" | "head" | "options" | "trace"
            )
        })
        .count();
    Some(GetProjectAPISummaryOutput {
        title,
        version,
        endpoint_count,
    })
}
