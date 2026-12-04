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
    let code = wire
        .optional::<String>("errorcode")
        .ok()?
        .unwrap_or_default();
    let need_retry = wire.optional::<bool>("needretry").ok()?.unwrap_or(false);
    let data = wire
        .optional::<std::collections::BTreeMap<String, Option<Vec<Option<TraceFields>>>>>("data")
        .ok()?;
    let mut selected = Vec::new();
    let mut matches = false;
    if let Some(data) = data {
        matches = data.is_empty() || (data.len() == 1 && data.contains_key(&input.waybill_no));
        for (waybill, rows) in data {
            let parsed = rows
                .unwrap_or_default()
                .into_iter()
                .map(scan)
                .collect::<Option<Vec<_>>>()?;
            if waybill == input.waybill_no {
                selected = parsed;
            }
        }
    }
    if !success {
        return Some(
            if need_retry
                || matches!(
                    code.as_str(),
                    "S04" | "S06" | "S07" | "S20" | "S30" | "S69" | "S302"
                )
            {
                Outcome::Unavailable
            } else {
                Outcome::Rejected
            },
        );
    }
    if !matches {
        return None;
    }
    let rows = selected;
    if rows.len() > 1000 {
        return None;
    }
    let mut events = Vec::with_capacity(rows.len());
    for (waybill, event) in rows {
        if (!waybill.is_empty() && waybill != input.waybill_no)
            || event.scan_type.is_empty()
            || event.op_time.is_empty()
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
        row.optional::<String>("waybillno")
            .ok()?
            .unwrap_or_default(),
        WaybillEvent {
            scan_type: row.optional::<String>("scantype").ok()?.unwrap_or_default(),
            op_time: row.optional::<String>("optime").ok()?.unwrap_or_default(),
            op_org_name: row
                .optional::<String>("oporgname")
                .ok()?
                .unwrap_or_default(),
        },
    ))
}
