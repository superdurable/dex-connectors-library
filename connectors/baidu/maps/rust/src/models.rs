// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Address and optional city selector.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GeocodeAddressInput {
    /// Street address to geocode.
    pub address: String,
    /// Optional city name or provider city selector.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub city: String,
}

/// Best BD-09 location and its precision measures.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GeocodeAddressOutput {
    /// East-west coordinate in degrees.
    #[serde(serialize_with = "serialize_coordinate")]
    pub longitude: f64,
    /// North-south coordinate in degrees.
    #[serde(serialize_with = "serialize_coordinate")]
    pub latitude: f64,
    /// Whether the provider reports an exact location.
    pub precise: bool,
    /// Absolute precision score, from zero to 100.
    pub confidence: i64,
    /// Address understanding score, from zero to 100.
    pub comprehension: i64,
    /// Provider match-precision label.
    pub level: String,
}

// Go emits whole degree coordinates as JSON integers.
fn serialize_coordinate<S: serde::Serializer>(
    value: &f64,
    serializer: S,
) -> Result<S::Ok, S::Error> {
    if value.fract() == 0.0 && value.abs() <= 180.0 {
        serializer.serialize_i64(*value as i64)
    } else {
        serializer.serialize_f64(*value)
    }
}
