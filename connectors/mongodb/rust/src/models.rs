// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};
use serde_json::{Map, Value};

/// Select the collection and Extended JSON filter for a bounded read.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct FindDocumentsInput {
    /// Collection in the configured database.
    pub collection: String,
    /// Extended JSON match expression. Null matches all documents.
    pub filter: Value,
}
/// Select the collection and ordered stages for a read-only aggregation.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct AggregateDocumentsInput {
    /// Collection in the configured database.
    pub collection: String,
    /// One to twenty read-only stages. A missing or empty pipeline selects defect.
    pub pipeline: Option<Vec<Value>>,
}
/// Bounded native results, also returned on truncation.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct DocumentSet {
    /// Cursor-ordered documents with BSON types encoded as canonical Extended JSON.
    pub documents: Vec<Map<String, Value>>,
}
