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

/// One location candidate in Amap provider order.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GeocodedLocation {
    /// Complete address returned by Amap.
    pub formatted_address: String,
    /// Province or direct-administered municipality.
    pub province: String,
    /// City when supplied as text.
    pub city: String,
    /// District when supplied as text.
    pub district: String,
    /// Administrative division code.
    pub adcode: String,
    /// East-west coordinate in degrees.
    #[serde(serialize_with = "serialize_coordinate")]
    pub longitude: f64,
    /// North-south coordinate in degrees.
    #[serde(serialize_with = "serialize_coordinate")]
    pub latitude: f64,
    /// Provider match-precision label.
    pub level: String,
}

/// Candidates returned by Amap.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GeocodeAddressOutput {
    /// Matched candidates in provider order. An empty list indicates no matches.
    pub locations: Option<Vec<GeocodedLocation>>,
}

impl Default for GeocodeAddressOutput {
    fn default() -> Self {
        Self {
            locations: Some(Vec::new()),
        }
    }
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
