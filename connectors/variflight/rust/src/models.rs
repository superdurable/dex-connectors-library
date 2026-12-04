// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Flight number and local departure date.
#[derive(Clone, Default, Debug, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetFlightStatusInput {
    /// Uppercase alphanumeric flight number.
    pub flight_number: String,
    /// Local departure date in YYYY-MM-DD format.
    pub departure_date: String,
}

/// Projected flight status returned by DataWorks.
#[derive(Clone, Default, Debug, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct FlightStatus {
    /// Provider flight number.
    pub flight_number: String,
    /// Provider status in English.
    pub state: String,
    /// Numeric provider status code.
    pub state_code: i64,
    /// Scheduled local departure timestamp.
    pub scheduled_departure: String,
    /// Actual local departure timestamp, if available.
    pub actual_departure: String,
}

/// A bounded page of flight statuses.
#[derive(Clone, Default, Debug, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetFlightStatusOutput {
    /// Total provider record count.
    pub total: usize,
    /// First twenty validated records in provider order.
    pub flights: Vec<FlightStatus>,
}
