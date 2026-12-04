// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{QueryTrackingInput, QueryTrackingOutput, TrackingEvent, provider_fields::TraceFields};
use dex_connectors_sdk::FailureKind;
pub(super) enum Outcome {
    Retrieved(QueryTrackingOutput),
    Rejected(FailureKind),
}

pub(super) fn decode(
    body: &[u8],
    input: &QueryTrackingInput,
    business_id: &str,
    status: u16,
) -> Option<Outcome> {
    let body = String::from_utf8_lossy(body);
    let wire = serde_json::from_str::<Option<TraceFields>>(&body)
        .ok()?
        .unwrap_or_default();
    let merchant = wire
        .optional::<String>("ebusinessid")
        .ok()?
        .unwrap_or_default();
    let carrier = wire
        .optional::<String>("shippercode")
        .ok()?
        .unwrap_or_default();
    let number = wire
        .optional::<String>("logisticcode")
        .ok()?
        .unwrap_or_default();
    let success = wire.optional::<bool>("success").ok()?;
    let rows = wire.optional::<Vec<Option<TraceFields>>>("traces").ok()?;
    let events = match rows {
        Some(rows) => Some(
            rows.into_iter()
                .map(|row| {
                    let row = row.unwrap_or_default();
                    Some(TrackingEvent {
                        time: row
                            .optional::<String>("accepttime")
                            .ok()?
                            .unwrap_or_default(),
                        content: row
                            .optional::<String>("acceptstation")
                            .ok()?
                            .unwrap_or_default(),
                    })
                })
                .collect::<Option<Vec<_>>>()?,
        ),
        None => None,
    };
    if !success? || status != 200 {
        return Some(Outcome::Rejected(FailureKind::ProviderRejection));
    }
    if merchant != business_id {
        return None;
    }
    let raw = wire
        .optional::<Box<serde_json::value::RawValue>>("state")
        .ok()??;
    let state = match raw.get().as_bytes().first()? {
        b'"' => serde_json::from_str::<String>(raw.get()).ok()?,
        b'-' | b'0'..=b'9' => raw.get().to_owned(),
        _ => return None,
    };
    let events = events?;
    if state.is_empty()
        || carrier != input.carrier_code
        || number != input.tracking_number
        || events
            .iter()
            .any(|event| event.time.is_empty() || event.content.is_empty())
    {
        return None;
    }
    Some(Outcome::Retrieved(QueryTrackingOutput {
        carrier_code: carrier,
        tracking_number: number,
        state,
        events,
    }))
}
