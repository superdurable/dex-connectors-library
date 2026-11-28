// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Select Mureka task status for this query.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetTaskStatusInput {
    /// Identifier returned by task creation.
    pub task_id: String,
}

/// Public Mureka task status returned to the Flow.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetTaskStatusOutput {
    /// Requested generation task identifier.
    pub task_id: String,
    /// Current song generation status.
    pub status: String,
    /// Generation model reported by Mureka.
    pub model: String,
}
