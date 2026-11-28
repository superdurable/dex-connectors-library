// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Identifiers for one authorized waybill.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct QueryTrackingInput {
    /// CarrierCode is the lowercase code from Kuaidi100's official carrier-code table.
    pub carrier_code: String,
    /// TrackingNumber is the 6–32 character carrier waybill number.
    pub tracking_number: String,
    /// Phone is the sender or recipient phone for carriers such as SF Express and ZTO; it is never returned.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub phone: String,
}

/// A projected tracking event.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct TrackingEvent {
    /// Time is the provider's event timestamp string.
    pub time: String,
    /// Content is the provider's parcel-status narrative.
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
    /// State is the provider's open state code; unknown future codes are preserved.
    pub state: String,
    /// Events contains the carrier events in provider order, newest first.
    pub events: Vec<TrackingEvent>,
}

impl QueryTrackingInput {
    pub(crate) fn is_valid(&self) -> bool {
        let carrier = self.carrier_code.as_bytes();
        let number = self.tracking_number.as_bytes();
        (1..=32).contains(&carrier.len())
            && carrier[0].is_ascii_lowercase()
            && carrier
                .iter()
                .all(|b| b.is_ascii_lowercase() || b.is_ascii_digit() || *b == b'_')
            && (self.phone.is_empty()
                || (4..=32).contains(&self.phone.len())
                    && self
                        .phone
                        .bytes()
                        .all(|b| b.is_ascii_digit() || b"+*#-".contains(&b)))
            && (6..=32).contains(&number.len())
            && number
                .iter()
                .all(|b| b.is_ascii_alphanumeric() || b"_-".contains(b))
    }
}
