// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Identifiers for one authorized waybill.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct QueryWaybillTraceInput {
    /// CarrierCode is the carrier cp_code, such as YTO.
    pub carrier_code: String,
    /// WaybillCode is the Cainiao electronic waybill number.
    pub waybill_code: String,
}

/// A projected tracking event.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct WaybillEvent {
    /// Action is the provider's event action code.
    pub action: String,
    /// Description is the provider's event description.
    pub description: String,
    /// Time is the provider's event timestamp in yyyy-MM-dd HH:mm:ss format.
    pub time: String,
}

/// Tracking events in provider order for one waybill.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct WaybillTrace {
    /// CarrierCode is the queried cp_code.
    pub carrier_code: String,
    /// WaybillCode is the queried electronic waybill number.
    pub waybill_code: String,
    /// Events are logistics events in the order returned by TOP.
    pub events: Vec<WaybillEvent>,
}
