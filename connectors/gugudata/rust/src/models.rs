// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Select GuGuData text segmentation for this query.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SegmentTextInput {
    /// Nonblank text of at most 2000 UTF-16 code units.
    pub text: String,
}

/// Public GuGuData text segmentation returned to the Flow.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SegmentTextOutput {
    /// Segmented words in provider order.
    pub segmented_text: String,
}
