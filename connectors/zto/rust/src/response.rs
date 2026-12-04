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
    let success = wire.optional::<bool>("status").ok()??;
    let code = wire.optional::<String>("statuscode").ok()??;
    wire.optional::<String>("message").ok()?;
    let rows = match wire.optional::<Vec<Option<TraceFields>>>("result").ok()? {
        Some(rows) => Some(rows.into_iter().map(scan).collect::<Option<Vec<_>>>()?),
        None => None,
    };
    if code.is_empty() {
        return None;
    }
    if !success {
        return Some(if code == "E500" {
            Outcome::Unavailable
        } else {
            Outcome::Rejected
        });
    }
    if code != "SYS000" {
        return None;
    }
    let rows = rows?;
    if rows.len() > 1000 {
        return None;
    }
    let mut events = Vec::with_capacity(rows.len());
    for (waybill, event) in rows {
        if (!waybill.is_empty() && waybill != input.bill_code)
            || event.scan_type.is_empty()
            || event.scan_date <= 0
        {
            return None;
        }
        events.push(event);
    }
    Some(Outcome::Found(WaybillTrace {
        bill_code: input.bill_code.clone(),
        events,
    }))
}
fn scan(row: Option<TraceFields>) -> Option<(String, WaybillEvent)> {
    let row = row.unwrap_or_default();
    Some((
        row.optional::<String>("billcode").ok()?.unwrap_or_default(),
        WaybillEvent {
            scan_type: row.optional::<String>("scantype").ok()?.unwrap_or_default(),
            scan_date: row.optional::<i64>("scandate").ok()?.unwrap_or_default(),
            scan_site_name: row
                .optional::<TraceFields>("scansite")
                .ok()?
                .unwrap_or_default()
                .optional::<String>("name")
                .ok()?
                .unwrap_or_default(),
        },
    ))
}
