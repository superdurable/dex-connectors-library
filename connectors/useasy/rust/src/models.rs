// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// One-based directory pagination.
#[derive(Clone, Default, Debug, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListAgentsInput {
    /// Zero selects page one.
    pub page: i64,
    /// Zero selects twenty agents.
    pub page_size: i64,
}
/// Public metadata for a contact center agent.
#[derive(Clone, Default, Debug, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct AgentSummary {
    /// Provider identifier.
    pub id: String,
    /// Work number.
    pub number: String,
    /// Whether the agent is active.
    pub enabled: bool,
}
/// Directory results in provider order.
#[derive(Clone, Default, Debug, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListAgentsOutput {
    /// One page of agent metadata.
    pub agents: Vec<AgentSummary>,
    /// One-based page number.
    pub page: i64,
    /// Total matching agents.
    pub total: i64,
    /// Total pages.
    pub total_pages: i64,
}
