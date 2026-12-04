// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

/// Select one knowledge page. Zero values use page one and a limit of twenty.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
#[serde(default)]
pub struct ListKnowledgeEntriesInput {
    /// One-based page up to one million.
    pub page: i64,
    /// Maximum number of entries from one to one hundred.
    pub limit: i64,
}

/// Page of public metadata in provider order.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
pub struct ListKnowledgeEntriesOutput {
    /// Returned entries, empty on failure branches.
    pub entries: Vec<KnowledgeEntry>,
    /// Number of matching entries.
    pub total: i64,
    /// Provider-reported one-based page number.
    pub page: i64,
    /// Provider-reported page size.
    pub limit: i64,
}

/// Knowledge metadata without the question or answer.
#[derive(Clone, serde::Deserialize, serde::Serialize)]
#[serde(rename_all = "camelCase")]
pub struct KnowledgeEntry {
    /// Positive provider identifier.
    pub id: i64,
    /// Category supplied by TiankeChat.
    pub category: String,
    /// Whether the entry is active.
    pub active: bool,
    /// Count of matches for the entry.
    pub hit_count: i64,
}
