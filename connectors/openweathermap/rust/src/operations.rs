// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// OpenWeatherMap getCurrentWeather query with a call-time credential source.
pub struct GetCurrentWeatherOperation(pub(crate) Arc<Client>);
impl Query for GetCurrentWeatherOperation {
    type Input = WeatherInput;
    type Output = CurrentWeatherOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetCurrentWeather::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        run_query(
            &self.0,
            call,
            "getCurrentWeather",
            "/data/2.5/weather",
            input,
            decode_weather,
        )
    }
}

/// Bind the getCurrentWeather Step to a OpenWeatherMap connection and its declared branches.
pub fn new_get_current_weather_step<I>(
    config: QueryStepConfig<I, GetCurrentWeatherOperation>,
) -> Result<QueryStep<I, GetCurrentWeatherOperation>, ValidationError> {
    if config.connection.provider != "openweathermap" {
        return Err(ValidationError::new(
            "OpenWeatherMap connection provider differs",
        ));
    }
    QueryStep::new(config)
}

/// OpenWeatherMap getForecast query with a call-time credential source.
pub struct GetForecastOperation(pub(crate) Arc<Client>);
impl Query for GetForecastOperation {
    type Input = WeatherInput;
    type Output = ForecastOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetForecast::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        run_query(
            &self.0,
            call,
            "getForecast",
            "/data/2.5/forecast",
            input,
            decode_forecast,
        )
    }
}

/// Bind the getForecast Step to a OpenWeatherMap connection and its declared branches.
pub fn new_get_forecast_step<I>(
    config: QueryStepConfig<I, GetForecastOperation>,
) -> Result<QueryStep<I, GetForecastOperation>, ValidationError> {
    if config.connection.provider != "openweathermap" {
        return Err(ValidationError::new(
            "OpenWeatherMap connection provider differs",
        ));
    }
    QueryStep::new(config)
}

fn run_query<O: Default>(
    client: &Client,
    call: &Call<'_>,
    operation: &str,
    path: &str,
    input: &WeatherInput,
    decode: impl FnOnce(&ProviderFields) -> Option<O>,
) -> QueryAttempt<O> {
    let failure = |kind, message| Failure::new(kind, "openweathermap", operation, message);
    let failed = |branch, kind, message| {
        QueryAttempt::branch(
            branch,
            O::default(),
            Receipt::default(),
            Some(failure(kind, message)),
        )
    };
    let retry =
        |kind, delay| QueryAttempt::retry(failure(kind, "OpenWeatherMap request failed"), delay);
    let Some(coords) = coordinates(input) else {
        return failed(
            "defect",
            FailureKind::Validation,
            "Invalid OpenWeatherMap query input",
        );
    };
    let key = match client.resolve_key(call) {
        Ok(key) => key,
        Err(kind) => return failed("defect", kind, "OpenWeatherMap credentials unavailable"),
    };
    let mut response = match client.send(&key, path, &coords) {
        Ok(r) => r,
        Err(kind) => return retry(kind, 0.0),
    };
    let status = response.status();
    let delay = providerhttp::parse_retry_after(
        response.headers().get("Retry-After").unwrap_or(""),
        SystemTime::now(),
    );
    match status {
        429 => return retry(FailureKind::RateLimit, delay),
        408 | 500.. => return retry(FailureKind::Availability, delay),
        404 => {
            return failed(
                "notFound",
                FailureKind::NotFound,
                "OpenWeatherMap record not found",
            );
        }
        200 => {}
        _ => {
            return failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "OpenWeatherMap rejected the request",
            );
        }
    }
    let body = match providerhttp::read_bounded_body(&mut response, client.max_response_bytes) {
        Ok(b) => b,
        Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
            return failed(
                "invalidResponse",
                FailureKind::ResponseTooLarge,
                "OpenWeatherMap response exceeded the configured limit",
            );
        }
        Err(_) => return retry(FailureKind::Availability, 0.0),
    };
    let output = serde_json::from_str::<ProviderFields>(&String::from_utf8_lossy(&body))
        .ok()
        .and_then(|fields| decode(&fields));
    match output {
        Some(record) => QueryAttempt::branch("found", record, Receipt::default(), None),
        None => failed(
            "invalidResponse",
            FailureKind::Protocol,
            "Invalid OpenWeatherMap response",
        ),
    }
}

fn coordinates(input: &WeatherInput) -> Option<String> {
    if !(-90.0..=90.0).contains(&input.latitude) || !(-180.0..=180.0).contains(&input.longitude) {
        return None;
    }
    let units = match input.units.as_str() {
        "" => "standard",
        value @ ("standard" | "metric" | "imperial") => value,
        _ => return None,
    };
    Some(format!(
        "&lat={}&lon={}&units={units}",
        degrees(input.latitude)?,
        degrees(input.longitude)?
    ))
}
// Go rounds tied shortest decimals to even and never uses an exponent for coordinates.
fn degrees(value: f64) -> Option<String> {
    let shortest = serde_json::Number::from_f64(value)?.to_string();
    let Some((mantissa, exponent)) = shortest.split_once("e-") else {
        return Some(shortest.strip_suffix(".0").unwrap_or(&shortest).to_owned());
    };
    let places = exponent.parse::<usize>().ok()?;
    let sign = if value.is_sign_negative() { "-" } else { "" };
    let digits = mantissa.trim_start_matches('-').replace('.', "");
    Some(format!(
        "{sign}0.{}{digits}",
        "0".repeat(places.checked_sub(1)?)
    ))
}
fn decode_weather(wire: &ProviderFields) -> Option<CurrentWeatherOutput> {
    let city = text(wire, "name")?;
    let temperature = temperature(wire)?;
    let conditions = records(wire, "weather")?;
    let mut descriptions = conditions
        .into_iter()
        .map(|item| text(&item.unwrap_or_default(), "description"));
    let description = descriptions.next()??;
    for next in descriptions {
        next?;
    }
    Some(CurrentWeatherOutput {
        city,
        temperature,
        description,
    })
}
fn decode_forecast(wire: &ProviderFields) -> Option<ForecastOutput> {
    let city = text(&object(wire, "city")?, "name")?;
    let mut entries = Vec::new();
    for item in records(wire, "list")? {
        let point = item?;
        let timestamp = point.0.get("dt")?.get().parse::<i64>().ok()?;
        if timestamp <= 0 {
            return None;
        }
        entries.push(ForecastEntry {
            timestamp,
            temperature: temperature(&point)?,
        });
    }
    Some(ForecastOutput { city, entries })
}
fn records(wire: &ProviderFields, key: &str) -> Option<Vec<Option<ProviderFields>>> {
    serde_json::from_str(wire.0.get(key)?.get()).ok()
}
fn object(wire: &ProviderFields, key: &str) -> Option<ProviderFields> {
    Some(
        serde_json::from_str::<Option<ProviderFields>>(wire.0.get(key).map_or("null", |v| v.get()))
            .ok()?
            .unwrap_or_default(),
    )
}
fn temperature(wire: &ProviderFields) -> Option<f64> {
    serde_json::from_str::<f64>(object(wire, "main")?.0.get("temp")?.get())
        .ok()
        .filter(|v| v.is_finite())
}
fn text(wire: &ProviderFields, key: &str) -> Option<String> {
    Some(
        serde_json::from_str::<Option<String>>(wire.0.get(key).map_or("null", |v| v.get()))
            .ok()?
            .unwrap_or_default(),
    )
}
