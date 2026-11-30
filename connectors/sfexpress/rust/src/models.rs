// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};
/// Select an application-owned waybill.
#[derive(Default, Clone, Debug, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct QueryRoutesInput {
    /// Waybill number consisting of 8–30 uppercase ASCII letters or digits.
    pub waybill_number: String,
}
/// Time and operation code of one standard route event.
#[derive(Default, Clone, Debug, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct RouteEvent {
    /// Provider-local event time.
    pub occurred_at: String,
    /// Provider event code.
    pub opcode: String,
}
/// Standard route history for the requested waybill.
#[derive(Default, Clone, Debug, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct RouteQueryResult {
    /// Provider waybill number.
    pub waybill_number: String,
    /// Up to 100 route events in provider order.
    pub routes: Vec<RouteEvent>,
}
