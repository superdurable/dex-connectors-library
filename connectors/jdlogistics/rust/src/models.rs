// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Identifiers for one authorized waybill.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct QueryWaybillTraceInput {
    /// WaybillNo is the authorized JD Logistics waybill number.
    pub waybill_no: String,
}

/// A projected tracking event.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct WaybillEvent {
    /// State is the provider's tracking status code.
    pub state: String,
    /// CategoryName is the tracking stage description.
    pub category_name: String,
    /// OperationTime is the scan time in yyyy-MM-dd HH:mm:ss format.
    pub operation_time: String,
}

/// Tracking events in provider order for one waybill.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct WaybillTrace {
    /// WaybillNo is the queried waybill number.
    pub waybill_no: String,
    /// Events follow the order returned by JD Logistics.
    pub events: Vec<WaybillEvent>,
}
