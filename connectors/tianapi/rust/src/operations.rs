// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// Look up one Chinese calendar date.
pub struct GetHolidayStatusOperation(pub(crate) Arc<Client>);
impl Query for GetHolidayStatusOperation {
    type Input = GetHolidayStatusInput;
    type Output = GetHolidayStatusOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetHolidayStatus::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let failure = |kind, message| Failure::new(kind, "tianapi", "getHolidayStatus", message);
        let failed = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                GetHolidayStatusOutput::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry =
            |kind, delay| QueryAttempt::retry(failure(kind, "TianAPI request failed"), delay);
        if input.date.len() != 10
            || !matches!(
                chrono::NaiveDate::parse_from_str(&input.date, "%Y-%m-%d"),
                Ok(date) if date.to_string() == input.date
            )
        {
            return failed(
                "defect",
                FailureKind::Validation,
                "Invalid TianAPI calendar date",
            );
        }
        let token = match self.0.api_key(call) {
            Ok(token) => token,
            Err(kind) => return failed("defect", kind, "TianAPI API key unavailable"),
        };
        let mut response = match self.0.lookup(&input.date, token.reveal()) {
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
                "TianAPI rejected the lookup",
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
        match decode_response(&body, &input.date) {
            Some((200, Some(output))) => {
                QueryAttempt::branch("found", output, Receipt::default(), None)
            }
            Some((130, _)) => retry(FailureKind::RateLimit, 0.0),
            Some((100 | 120, _)) => retry(FailureKind::Availability, 0.0),
            Some((code, _)) if code != 200 => failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "TianAPI rejected the holiday request",
            ),
            _ => failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid TianAPI holiday response",
            ),
        }
    }
}
/// Bind the getHolidayStatus Query to the provider connection and its branch targets.
pub fn new_get_holiday_status_step<Input>(
    config: QueryStepConfig<Input, GetHolidayStatusOperation>,
) -> Result<QueryStep<Input, GetHolidayStatusOperation>, ValidationError> {
    if config.connection.provider != "tianapi" {
        return Err(ValidationError::new("TianAPI provider differs"));
    }
    QueryStep::new(config)
}

fn decode_response(body: &[u8], date: &str) -> Option<(i64, Option<GetHolidayStatusOutput>)> {
    let fields: ProviderFields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let code = member::<i64>(&fields, "code").ok()??;
    let result = member::<ProviderFields>(&fields, "result")
        .ok()?
        .unwrap_or_default();
    let items = member::<Vec<Option<ProviderFields>>>(&result, "list")
        .ok()?
        .unwrap_or_default();
    let count = items.len();
    let mut output = None;
    for item in items.into_iter().flatten() {
        let returned_date = member::<String>(&item, "date").ok()?;
        let day_code = member::<i64>(&item, "daycode").ok()?;
        let is_not_work = member::<i64>(&item, "isnotwork").ok()?;
        if count == 1
            && returned_date.as_deref() == Some(date)
            && let (Some(day_code @ 0..=3), Some(is_not_work @ 0..=1)) = (day_code, is_not_work)
        {
            output = Some(GetHolidayStatusOutput {
                date: date.to_owned(),
                day_code: day_code as i32,
                is_not_work: is_not_work as i32,
            });
        }
    }
    Some((code, output))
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
