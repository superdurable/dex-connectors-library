// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Identifiers for one authorized waybill.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct QueryWaybillTraceInput {
    /// BillCode is the ZTO waybill number.
    pub bill_code: String,
}

/// A projected tracking event.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct WaybillEvent {
    /// ScanType is the ZTO scan type, such as 收件 or 签收.
    pub scan_type: String,
    /// ScanDate is the Unix timestamp in milliseconds.
    pub scan_date: i64,
    /// ScanSiteName is the scanning site's name, when available.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub scan_site_name: String,
}

/// Tracking events in provider order for one waybill.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct WaybillTrace {
    /// BillCode is the queried waybill number.
    pub bill_code: String,
    /// Events follow the order returned by ZTO.
    pub events: Vec<WaybillEvent>,
}
