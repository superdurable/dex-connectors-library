// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{QueryTrackingInput, QueryTrackingOutput, TrackingEvent, provider_fields::TraceFields};
use dex_connectors_sdk::FailureKind;
pub(super) enum Outcome {
    Retrieved(QueryTrackingOutput),
    Rejected(FailureKind),
    Unavailable,
}

pub(super) fn decode(body: &[u8], input: &QueryTrackingInput, status: u16) -> Option<Outcome> {
    let body = String::from_utf8_lossy(body);
    let wire = serde_json::from_str::<Option<TraceFields>>(&body)
        .ok()?
        .unwrap_or_default();
    let carrier = wire.optional::<String>("com").ok()?.unwrap_or_default();
    let number = wire.optional::<String>("nu").ok()?.unwrap_or_default();
    let state = wire.optional::<String>("state").ok()?.unwrap_or_default();
    let code = wire
        .optional::<String>("returncode")
        .ok()?
        .unwrap_or_default();
    let provider_status = wire.optional::<String>("status").ok()?.unwrap_or_default();
    let success = wire.optional::<bool>("result").ok()?;
    let rows = wire.optional::<Vec<Option<TraceFields>>>("data").ok()?;
    let events = match rows {
        Some(rows) => Some(
            rows.into_iter()
                .map(|row| {
                    let row = row.unwrap_or_default();
                    Some(TrackingEvent {
                        time: row.optional::<String>("time").ok()?.unwrap_or_default(),
                        content: row.optional::<String>("context").ok()?.unwrap_or_default(),
                    })
                })
                .collect::<Option<Vec<_>>>()?,
        ),
        None => None,
    };
    if success == Some(false) {
        return Some(match code.as_str() {
            "501" | "502" => Outcome::Unavailable,
            "504" => Outcome::Rejected(FailureKind::RateLimit),
            "503" | "601" => Outcome::Rejected(FailureKind::Authentication),
            _ => Outcome::Rejected(FailureKind::ProviderRejection),
        });
    }
    if status != 200 {
        return Some(Outcome::Rejected(FailureKind::ProviderRejection));
    }
    if provider_status != "200" {
        return None;
    }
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
