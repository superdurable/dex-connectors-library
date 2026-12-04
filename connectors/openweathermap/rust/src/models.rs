// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Coordinates and temperature units for a weather query.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct WeatherInput {
    /// Degrees north in [-90, 90].
    pub latitude: f64,
    /// Degrees east in [-180, 180].
    pub longitude: f64,
    /// Temperature units (standard, metric or imperial). Blank selects standard.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub units: String,
}

/// Current conditions at the requested location.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct CurrentWeatherOutput {
    /// Provider location name.
    pub city: String,
    /// Current temperature in the requested units.
    pub temperature: f64,
    /// First reported weather condition.
    pub description: String,
}

/// One three-hour forecast point.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct ForecastEntry {
    /// UTC Unix timestamp in seconds.
    pub timestamp: i64,
    /// Temperature in the requested units.
    pub temperature: f64,
}

/// Five-day forecast at the requested location.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct ForecastOutput {
    /// Provider location name.
    pub city: String,
    /// Ordered forecast points, possibly empty.
    pub entries: Vec<ForecastEntry>,
}
