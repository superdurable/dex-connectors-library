// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Select Doc2X task status for this query.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetParseStatusInput {
    /// Opaque uid returned by PDF preupload.
    pub uid: String,
}

/// Public Doc2X task status returned to the Flow.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetParseStatusOutput {
    /// Current processing, failed or success state.
    pub status: String,
    /// Completion percentage from zero to one hundred. Missing progress defaults to zero.
    pub progress: i64,
}
