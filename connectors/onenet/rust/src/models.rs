// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};
/// Select one device in the configured product.
#[derive(Default, Clone, Debug, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct QueryDeviceDetailInput {
    /// Name shown in OneNET Device Management.
    pub device_name: String,
}
/// Nonsecret device metadata returned by OneNET.
#[derive(Default, Clone, Debug, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct DeviceDetail {
    /// Provider's product identifier.
    pub product_id: String,
    /// Device identity in the product.
    pub device_name: String,
    /// Zero when offline, one when online and two before activation.
    pub status: i64,
    /// Optional device description.
    pub description: String,
    /// Provider timestamp for device creation.
    pub create_time: String,
    /// Provider timestamp for the last online transition.
    pub last_online_time: String,
}
