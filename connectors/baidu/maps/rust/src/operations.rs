// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// Resolve a Chinese street address using Baidu Maps.
pub struct GeocodeAddressOperation(pub(crate) Arc<Client>);
impl Query for GeocodeAddressOperation {
    type Input = GeocodeAddressInput;
    type Output = GeocodeAddressOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GeocodeAddress::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let failure = |kind, message| Failure::new(kind, "baidu-maps", "geocodeAddress", message);
        let failed = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                GeocodeAddressOutput::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry =
            |kind, delay| QueryAttempt::retry(failure(kind, "Baidu Maps request failed"), delay);
        if input.address.trim().is_empty() || input.address.len() > 128 || input.city.len() > 128 {
            return failed("defect", FailureKind::Validation, "Invalid address or city");
        }
        let mut response = match self.0.send(call, input) {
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
                "Provider rejected the geocoding request",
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
        match decode_geocode_response(&body) {
            Some(GeocodeResponse::Locations(output)) => {
                QueryAttempt::branch("geocoded", output, Receipt::default(), None)
            }
            Some(GeocodeResponse::Retry(kind)) => retry(kind, delay),
            Some(GeocodeResponse::Rejected(kind)) => failed(
                "providerRejected",
                kind,
                "Provider rejected the geocoding request",
            ),
            None => failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid geocoding response",
            ),
        }
    }
}
/// Bind the geocodeAddress Query to the provider connection and its branch targets.
pub fn new_geocode_address_step<Input>(
    config: QueryStepConfig<Input, GeocodeAddressOperation>,
) -> Result<QueryStep<Input, GeocodeAddressOperation>, ValidationError> {
    if config.connection.provider != "baidu-maps" {
        return Err(ValidationError::new("Baidu Maps provider differs"));
    }
    QueryStep::new(config)
}

enum GeocodeResponse {
    Locations(GeocodeAddressOutput),
    Retry(FailureKind),
    Rejected(FailureKind),
}

fn decode_geocode_response(body: &[u8]) -> Option<GeocodeResponse> {
    let fields: ProviderFields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let status = fields.value::<i64>("status").ok()??;
    let result = fields
        .value::<ProviderFields>("result")
        .ok()?
        .unwrap_or_default();
    let point = result
        .value::<ProviderFields>("location")
        .ok()?
        .unwrap_or_default();
    let longitude = point.value::<f64>("lng").ok()?;
    let latitude = point.value::<f64>("lat").ok()?;
    let precise = result.value::<i64>("precise").ok()?;
    let confidence = result.value::<i64>("confidence").ok()?;
    let comprehension = result.value::<i64>("comprehension").ok()?;
    let level = result.value::<String>("level").ok()?.unwrap_or_default();
    if status != 0 {
        return Some(match status {
            1 => GeocodeResponse::Retry(FailureKind::Availability),
            2 => GeocodeResponse::Rejected(FailureKind::Validation),
            3 | 102 | 200..=299 => GeocodeResponse::Rejected(FailureKind::Authorization),
            4 | 300..=399 => GeocodeResponse::Rejected(FailureKind::QuotaExhausted),
            5 | 101 => GeocodeResponse::Rejected(FailureKind::Authentication),
            _ => GeocodeResponse::Rejected(FailureKind::ProviderRejection),
        });
    }
    let (longitude, latitude, confidence, comprehension, precise) =
        (longitude?, latitude?, confidence?, comprehension?, precise?);
    if !(-180.0..=180.0).contains(&longitude)
        || !(-90.0..=90.0).contains(&latitude)
        || !(0..=100).contains(&confidence)
        || !(0..=100).contains(&comprehension)
        || !matches!(precise, 0 | 1)
    {
        return None;
    }
    Some(GeocodeResponse::Locations(GeocodeAddressOutput {
        longitude,
        latitude,
        precise: precise == 1,
        confidence,
        comprehension,
        level,
    }))
}
