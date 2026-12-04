// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;
/// Typed input for setUserProperties.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SetUserPropertiesInput {
    /// Permanent Heap user identity.
    pub identity: String,
    /// Non-secret property names and string values.
    pub properties: Option<BTreeMap<String, String>>,
}
/// Heap acknowledgement for setUserProperties.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct UserPropertiesResult {
    /// True when Heap accepted the write.
    pub accepted: bool,
}
/// Typed input for setAccountProperties.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SetAccountPropertiesInput {
    /// Permanent Heap account identity.
    pub account_id: String,
    /// Non-secret property names and string values.
    pub properties: Option<BTreeMap<String, String>>,
}
/// Heap acknowledgement for setAccountProperties.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct AccountPropertiesResult {
    /// True when Heap accepted the write.
    pub accepted: bool,
}
/// Typed input for trackEvent.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct TrackEventInput {
    /// Permanent Heap user identity.
    pub identity: String,
    /// Custom event name.
    pub event: String,
    /// RFC3339 time or empty for ingestion time.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub timestamp: String,
    /// Non-secret property names and string values.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub properties: Option<BTreeMap<String, String>>,
}
/// Heap acknowledgement for trackEvent.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct EventTracked {
    /// True when Heap accepted the write.
    pub accepted: bool,
}
