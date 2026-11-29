// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

/// Existing signing flow to inspect.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
#[serde(default)]
pub struct GetSignFlowStatusInput {
    /// eSign signing flow identifier.
    #[serde(rename = "signFlowId")]
    pub sign_flow_id: String,
}
/// Signing flow identifier and numeric status.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
#[serde(default)]
pub struct GetSignFlowStatusOutput {
    /// Identifier of the requested signing flow.
    #[serde(rename = "signFlowId")]
    pub sign_flow_id: String,
    /// Nonnegative signing status returned by eSign.
    #[serde(rename = "signFlowStatus")]
    pub sign_flow_status: i64,
}
