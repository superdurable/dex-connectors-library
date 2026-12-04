// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Identifiers for one authorized waybill.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct QueryTrackingInput {
    /// CarrierCode is the uppercase code from KuaidiBird's official carrier table.
    pub carrier_code: String,
    /// TrackingNumber is the carrier waybill number, at most 30 characters.
    pub tracking_number: String,
}

/// A projected tracking event.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct TrackingEvent {
    /// Time is the event timestamp string returned by KuaidiBird.
    pub time: String,
    /// Content is the carrier's event description; carriers may include contact details in this text.
    pub content: String,
}

/// Tracking events in provider order for one waybill.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct QueryTrackingOutput {
    /// CarrierCode is the provider-confirmed carrier code.
    pub carrier_code: String,
    /// TrackingNumber is the provider-confirmed waybill number.
    pub tracking_number: String,
    /// State is the provider's open state code, preserving unknown future codes.
    pub state: String,
    /// Events preserves the provider's event order.
    pub events: Vec<TrackingEvent>,
}

impl QueryTrackingInput {
    pub(crate) fn is_valid(&self) -> bool {
        let carrier = self.carrier_code.as_bytes();
        let number = self.tracking_number.as_bytes();
        (2..=20).contains(&carrier.len())
            && carrier[0].is_ascii_uppercase()
            && carrier
                .iter()
                .all(|b| b.is_ascii_uppercase() || b.is_ascii_digit())
            && (6..=30).contains(&number.len())
            && number
                .iter()
                .all(|b| b.is_ascii_alphanumeric() || b"_-".contains(b))
    }
}
