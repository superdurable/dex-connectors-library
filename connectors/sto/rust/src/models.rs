// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Identifiers for one authorized waybill.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct QueryWaybillTraceInput {
    /// WaybillNo is the STO waybill number.
    pub waybill_no: String,
}

/// A projected tracking event.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct WaybillEvent {
    /// ScanType is the provider's scan type, such as 收件 or 签收.
    pub scan_type: String,
    /// OpTime is the scan time in yyyy-MM-dd HH:mm:ss format.
    pub op_time: String,
    /// OpOrgName is the scanning branch name, when available.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub op_org_name: String,
}

/// Tracking events in provider order for one waybill.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct WaybillTrace {
    /// WaybillNo is the queried waybill number.
    pub waybill_no: String,
    /// Events follow the order returned by STO.
    pub events: Vec<WaybillEvent>,
}
