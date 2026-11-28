// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{QueryWaybillTraceInput, WaybillEvent, WaybillTrace, provider_fields::TraceFields};

pub(super) enum Outcome {
    Found(WaybillTrace),
    Rejected,
    Unavailable,
}
pub(super) fn decode(body: &[u8], input: &QueryWaybillTraceInput) -> Option<Outcome> {
    let wire: TraceFields = serde_json::from_slice(body).ok()?;
    let success = wire.optional::<bool>("success").ok()??;
    let code = wire.optional::<i64>("code").ok()??;
    let data = wire.optional::<TraceFields>("data").ok()?;
    let rows = match data {
        Some(data) => Some(
            data.optional::<Vec<Option<TraceFields>>>("tracedetails")
                .ok()?
                .unwrap_or_default()
                .into_iter()
                .map(scan)
                .collect::<Option<Vec<_>>>()?,
        ),
        None => None,
    };
    if !success || code != 0 {
        return Some(if (4000..5000).contains(&code) {
            Outcome::Unavailable
        } else {
            Outcome::Rejected
        });
    }
    let rows = rows?;
    if rows.len() > 1000 {
        return None;
    }
    let mut events = Vec::with_capacity(rows.len());
    for (waybill, event) in rows {
        if (!waybill.is_empty() && waybill != input.waybill_no)
            || event.state.is_empty()
            || event.operation_time.is_empty()
        {
            return None;
        }
        events.push(event);
    }
    Some(Outcome::Found(WaybillTrace {
        waybill_no: input.waybill_no.clone(),
        events,
    }))
}
fn scan(row: Option<TraceFields>) -> Option<(String, WaybillEvent)> {
    let row = row.unwrap_or_default();
    Some((
        row.optional::<String>("waybillcode")
            .ok()?
            .unwrap_or_default(),
        WaybillEvent {
            state: row.optional::<String>("state").ok()?.unwrap_or_default(),
            category_name: row
                .optional::<String>("categoryname")
                .ok()?
                .unwrap_or_default(),
            operation_time: row
                .optional::<String>("operationtime")
                .ok()?
                .unwrap_or_default(),
        },
    ))
}
