// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// Read flight status for a local departure date.
pub struct GetFlightStatusOperation(pub(crate) Arc<Client>);
impl Query for GetFlightStatusOperation {
    type Input = GetFlightStatusInput;
    type Output = GetFlightStatusOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetFlightStatus::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let failure = |kind, message| Failure::new(kind, "variflight", "getFlightStatus", message);
        let failed = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                GetFlightStatusOutput::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry =
            |kind, delay| QueryAttempt::retry(failure(kind, "VariFlight request failed"), delay);
        if !(3..=8).contains(&input.flight_number.len())
            || !input
                .flight_number
                .bytes()
                .all(|b| b.is_ascii_uppercase() || b.is_ascii_digit())
            || chrono::NaiveDate::parse_from_str(&input.departure_date, "%Y-%m-%d").map_or(
                true,
                |d| {
                    d.format("%Y-%m-%d").to_string() != input.departure_date
                        || input.departure_date.len() != 10
                },
            )
        {
            return failed(
                "defect",
                FailureKind::Validation,
                "Invalid flight number or departure date",
            );
        }
        let keys = match self.0.signing_credentials(call) {
            Ok(keys) => keys,
            Err(kind) => return failed("defect", kind, "Connection credentials unavailable"),
        };
        let mut response = match self.0.lookup(input, &keys) {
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
                FailureKind::ProviderRejection,
                "VariFlight rejected flight lookup",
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
        let json = String::from_utf8_lossy(&body);
        let invalid = || {
            failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid VariFlight flight data",
            )
        };
        if json.trim_start().starts_with('{') {
            let code = serde_json::from_str::<ProviderFields>(&json)
                .ok()
                .and_then(|f| number(&f, "error_code"));
            return match code {
                Some(10) => QueryAttempt::branch(
                    "noData",
                    Self::Output::default(),
                    Receipt::default(),
                    None,
                ),
                Some(500) => retry(FailureKind::Availability, 0.0),
                Some(_) => failed(
                    "providerRejected",
                    FailureKind::ProviderRejection,
                    "VariFlight rejected flight lookup",
                ),
                None => invalid(),
            };
        }
        let Ok(records) = serde_json::from_str::<Vec<ProviderFields>>(&json) else {
            return invalid();
        };
        let total = records.len();
        let mut flights = Vec::with_capacity(total.min(20));
        for record in records {
            let Some(flight) = decode_flight(&record) else {
                return invalid();
            };
            if flights.len() < 20 {
                flights.push(flight);
            }
        }
        QueryAttempt::branch(
            "found",
            GetFlightStatusOutput { total, flights },
            Receipt::default(),
            None,
        )
    }
}
/// Bind the getFlightStatus Query to the provider connection and its branch targets.
pub fn new_get_flight_status_step<Input>(
    config: QueryStepConfig<Input, GetFlightStatusOperation>,
) -> Result<QueryStep<Input, GetFlightStatusOperation>, ValidationError> {
    if config.connection.provider != "variflight" {
        return Err(ValidationError::new("VariFlight provider differs"));
    }
    QueryStep::new(config)
}

fn number(fields: &ProviderFields, key: &str) -> Option<i64> {
    serde_json::from_str(fields.0.get(key)?.get()).ok()
}
fn decode_flight(fields: &ProviderFields) -> Option<FlightStatus> {
    let flight = FlightStatus {
        flight_number: text(fields, "flightno")?,
        state: text(fields, "flightstate")?,
        state_code: number(fields, "flightstatenum")?,
        scheduled_departure: text(fields, "flightdeptimeplandate")?,
        actual_departure: text(fields, "flightdeptimedate")?,
    };
    if flight.flight_number.is_empty()
        || flight.state.is_empty()
        || flight.state.contains(['\r', '\n', '\0'])
        || flight.scheduled_departure.len() > 64
        || flight.actual_departure.len() > 64
    {
        return None;
    }
    Some(flight)
}
fn text(fields: &ProviderFields, key: &str) -> Option<String> {
    match fields.0.get(key).map(|value| value.get()) {
        None | Some("null") => Some(String::new()),
        Some(value) => serde_json::from_str(value).ok(),
    }
}
