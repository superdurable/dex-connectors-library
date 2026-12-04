// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Zero-based contract window.
#[derive(Clone, Default, Debug, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListContractsInput {
    /// Offset of the first contract.
    pub offset: i64,
    /// Zero selects twenty contracts.
    pub limit: i64,
}
/// Public metadata for a contract.
#[derive(Clone, Default, Debug, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ContractSummary {
    /// Provider identifier.
    pub id: String,
    /// Provider workflow state.
    pub status: String,
}
/// Directory results in provider order.
#[derive(Clone, Default, Debug, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListContractsOutput {
    /// One page of contract statuses.
    pub contracts: Vec<ContractSummary>,
    /// Total matching contracts.
    pub total_count: i64,
    /// Next offset, or zero for a terminal page.
    pub next_offset: i64,
}
