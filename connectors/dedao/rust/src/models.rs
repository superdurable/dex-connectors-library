// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Select Dedao task status for this query.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetNoteTaskStatusInput {
    /// Task ID returned by an asynchronous note-save request.
    #[serde(rename = "taskID")]
    pub task_id: String,
}

/// Public Dedao task status returned to the Flow.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetNoteTaskStatusOutput {
    /// Task identifier supplied by the caller.
    #[serde(rename = "taskID")]
    pub task_id: String,
    /// Current pending, processing, success or failed state.
    pub status: String,
    /// Resulting note identifier, empty when omitted by the provider.
    #[serde(rename = "noteID")]
    pub note_id: String,
}
