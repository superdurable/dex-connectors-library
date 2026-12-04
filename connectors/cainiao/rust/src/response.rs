// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{QueryWaybillTraceInput, WaybillEvent, WaybillTrace, provider_fields::TraceFields};

pub(super) enum Outcome {
    Found(WaybillTrace),
    Rejected,
}
pub(super) fn decode(body: &[u8], input: &QueryWaybillTraceInput) -> Option<Outcome> {
    let wire: TraceFields = serde_json::from_slice(body).ok()?;
    let error = wire.optional::<TraceFields>("error_response").ok()?;
    let history = wire
        .optional::<TraceFields>("cainiao_waybill_logisticstrace_get_response")
        .ok()?;
    if let Some(error) = error {
        if history.is_some() {
            return None;
        }
        error.optional::<String>("msg").ok()?;
        error.optional::<String>("sub_code").ok()?;
        let code = error.optional::<serde_json::Value>("code").ok()??;
        if !code.is_number()
            && !code.as_str().is_some_and(|s| {
                s.trim() == s && serde_json::from_str::<serde_json::Number>(s).is_ok()
            })
        {
            return None;
        }
        return Some(Outcome::Rejected);
    }
    let rows = history?
        .optional::<TraceFields>("logistics_detail_dto_list")
        .ok()??
        .optional::<Vec<TraceFields>>("logistics_detail_dto")
        .ok()??;
    if rows.len() > 1000 {
        return None;
    }
    let mut events = Vec::with_capacity(rows.len());
    for row in rows {
        let action: String = row.optional("action").ok()??;
        let description: String = row.optional("description").ok()??;
        let time: String = row.optional("time").ok()??;
        if action.is_empty() || description.is_empty() || time.is_empty() {
            return None;
        }
        events.push(WaybillEvent {
            action,
            description,
            time,
        });
    }
    Some(Outcome::Found(WaybillTrace {
        carrier_code: input.carrier_code.clone(),
        waybill_code: input.waybill_code.clone(),
        events,
    }))
}
