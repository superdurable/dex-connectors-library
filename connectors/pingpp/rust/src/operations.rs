// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// Read the payment status of a single charge.
pub struct GetChargeStatusOperation(pub(crate) Arc<Client>);
impl Query for GetChargeStatusOperation {
    type Input = GetChargeStatusInput;
    type Output = GetChargeStatusOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetChargeStatus::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let failure = |kind, message| Failure::new(kind, "pingpp", "getChargeStatus", message);
        let failed = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                GetChargeStatusOutput::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry =
            |kind, delay| QueryAttempt::retry(failure(kind, "Ping++ request failed"), delay);
        if !input.charge_id.strip_prefix("ch_").is_some_and(|suffix| {
            !suffix.is_empty()
                && suffix.len() <= 125
                && suffix
                    .bytes()
                    .all(|b| b.is_ascii_alphanumeric() || b == b'_' || b == b'-')
        }) {
            return failed(
                "defect",
                FailureKind::Validation,
                "Invalid charge identifier",
            );
        }
        let path = format!("/v1/charges/{}", input.charge_id);
        let mut response = match self.0.send(call, &path) {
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
        if matches!(status, 403 | 429) {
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
        if status == 404 {
            return failed(
                "notFound",
                FailureKind::ProviderRejection,
                "Charge was not found",
            );
        }
        if status != 200 {
            return failed(
                "providerRejected",
                match status {
                    400 => FailureKind::Validation,
                    401 => FailureKind::Authentication,
                    _ => FailureKind::ProviderRejection,
                },
                "Ping++ rejected the lookup",
            );
        }
        match decode(&body, input) {
            Some(output) => QueryAttempt::branch("fetched", output, Receipt::default(), None),
            None => failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid provider response",
            ),
        }
    }
}
/// Bind the getChargeStatus Query to the provider connection and its branch targets.
pub fn new_get_charge_status_step<Input>(
    config: QueryStepConfig<Input, GetChargeStatusOperation>,
) -> Result<QueryStep<Input, GetChargeStatusOperation>, ValidationError> {
    if config.connection.provider != "pingpp" {
        return Err(ValidationError::new("Ping++ provider differs"));
    }
    QueryStep::new(config)
}

fn decode(body: &[u8], input: &GetChargeStatusInput) -> Option<GetChargeStatusOutput> {
    let wire: ProviderFields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let text = |name: &str| serde_json::from_str::<String>(wire.0.get(name)?.get()).ok();
    let flag = |name: &str| serde_json::from_str::<bool>(wire.0.get(name)?.get()).ok();
    let charge_id = text("id")?;
    if charge_id != input.charge_id || text("object")? != "charge" {
        return None;
    }
    Some(GetChargeStatusOutput {
        charge_id,
        paid: flag("paid")?,
        refunded: flag("refunded")?,
        reversed: flag("reversed")?,
        live_mode: flag("livemode")?,
    })
}
