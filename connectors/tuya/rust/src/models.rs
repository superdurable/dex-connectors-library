// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};
/// Select one device linked to the project.
#[derive(Default, Clone, Debug, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetDeviceDetailsInput {
    /// Device ID from the Tuya cloud project Devices tab.
    pub device_id: String,
}
/// Nonsecret device metadata returned by Tuya.
#[derive(Default, Clone, Debug, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct DeviceDetail {
    /// Provider device identifier.
    pub device_id: String,
    /// Display name.
    pub name: String,
    /// Provider connectivity state.
    pub online: bool,
    /// Product category code.
    pub category: String,
    /// Provider product identifier.
    pub product_id: String,
    /// First pairing time in Unix seconds.
    pub created_at_unix: i64,
    /// Last update time in Unix seconds.
    pub updated_at_unix: i64,
}
