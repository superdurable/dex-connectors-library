// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// Resolve a Chinese street address using Amap.
pub struct GeocodeAddressOperation(pub(crate) Arc<Client>);
impl Query for GeocodeAddressOperation {
    type Input = GeocodeAddressInput;
    type Output = GeocodeAddressOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GeocodeAddress::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let failure = |kind, message| Failure::new(kind, "amap", "geocodeAddress", message);
        let failed = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                GeocodeAddressOutput::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry = |kind, delay| QueryAttempt::retry(failure(kind, "Amap request failed"), delay);
        if input.address.trim().is_empty() || input.address.len() > 512 || input.city.len() > 128 {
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
    if config.connection.provider != "amap" {
        return Err(ValidationError::new("Amap provider differs"));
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
    let status = fields.value::<String>("status").ok()??;
    let code = fields.value::<String>("infocode").ok()??;
    let count = fields.value::<String>("count").ok()?.unwrap_or_default();
    let candidates = fields.value::<Vec<ProviderFields>>("geocodes").ok()?;
    if code.is_empty() {
        return None;
    }
    if status == "0" {
        return Some(match code.as_str() {
            "10000" => GeocodeResponse::Locations(GeocodeAddressOutput { locations: None }),
            "10004" | "10014" => GeocodeResponse::Retry(FailureKind::RateLimit),
            "10001" | "10013" => GeocodeResponse::Rejected(FailureKind::Authentication),
            "10002" | "10005" | "10007" | "10009" | "10012" => {
                GeocodeResponse::Rejected(FailureKind::Authorization)
            }
            "10003" | "10010" => GeocodeResponse::Rejected(FailureKind::QuotaExhausted),
            "20000" | "20001" => GeocodeResponse::Rejected(FailureKind::Validation),
            _ => GeocodeResponse::Rejected(FailureKind::ProviderRejection),
        });
    }
    let candidates = candidates?;
    if status != "1"
        || code != "10000"
        || count.parse::<i64>().ok()? != candidates.len() as i64
        || candidates.len() > 100
    {
        return None;
    }
    let locations = candidates
        .iter()
        .map(decode_candidate)
        .collect::<Option<Vec<_>>>()?;
    Some(GeocodeResponse::Locations(GeocodeAddressOutput {
        locations: Some(locations),
    }))
}
fn decode_candidate(fields: &ProviderFields) -> Option<GeocodedLocation> {
    let location = fields.value::<String>("location").ok()??;
    let (east, north) = location.split_once(',')?;
    let longitude = east.parse::<f64>().ok()?;
    let latitude = north.parse::<f64>().ok()?;
    if !(-180.0..=180.0).contains(&longitude) || !(-90.0..=90.0).contains(&latitude) {
        return None;
    }
    let optional_region = |name| {
        fields
            .value::<String>(name)
            .ok()
            .flatten()
            .unwrap_or_default()
    };
    Some(GeocodedLocation {
        formatted_address: fields.value("formatted_address").ok()?.unwrap_or_default(),
        province: optional_region("province"),
        city: optional_region("city"),
        district: optional_region("district"),
        adcode: fields.value("adcode").ok()?.unwrap_or_default(),
        level: fields.value("level").ok()?.unwrap_or_default(),
        longitude,
        latitude,
    })
}
