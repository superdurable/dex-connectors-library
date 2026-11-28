// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Select Vidu task status for this query.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetTaskStatusInput {
    /// Identifier returned by task creation.
    pub task_id: String,
}

/// Public Vidu task status returned to the Flow.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetTaskStatusOutput {
    /// Requested generation task identifier.
    pub task_id: String,
    /// Current video generation state.
    pub state: String,
    /// Provider failure code, or empty.
    pub error_code: String,
    /// Credits consumed by the task.
    pub credits: i64,
    /// Produced media identifiers in provider order.
    pub creation_ids: Vec<String>,
}
