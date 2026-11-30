// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};
use serde_json::Value;

/// Input to the UpdateDocument operation.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase", default)]
pub struct UpdateDocumentInput {
    /// Concrete lowercase index name.
    pub index: String,
    /// Stable caller-supplied document ID.
    pub document_id: String,
    /// Absolute field values to merge into the existing document.
    pub fields: Value,
}

/// Input to the CreateDocument operation.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase", default)]
pub struct CreateDocumentInput {
    /// Concrete lowercase index name.
    pub index: String,
    /// Complete JSON object to store.
    pub source: Value,
}

/// Input to the IndexDocument operation.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase", default)]
pub struct IndexDocumentInput {
    /// Concrete lowercase index name.
    pub index: String,
    /// Stable caller-supplied document ID.
    pub document_id: String,
    /// Complete JSON object to store.
    pub source: Value,
}

/// Input to the DeleteDocument operation.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase", default)]
pub struct DeleteDocumentInput {
    /// Concrete lowercase index name.
    pub index: String,
    /// Stable ID of the document to delete.
    pub document_id: String,
}

/// Confirmed result of an absolute replacement.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase", default)]
pub struct IndexedDocument {
    /// Index that confirmed the replacement.
    pub index: String,
    /// Document ID reported by the provider.
    pub id: String,
}

/// Confirmed result of a stable-ID deletion.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase", default)]
pub struct DeletedDocument {
    /// Index that confirmed absence.
    pub index: String,
    /// Document ID reported by the provider.
    pub id: String,
    /// True when this request deleted an existing document.
    pub was_deleted: bool,
}

/// Input to the GetDocument operation.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase", default)]
pub struct GetDocumentInput {
    /// Concrete lowercase index name.
    pub index: String,
    /// ID of the document to retrieve.
    pub document_id: String,
}

/// A document retrieved by stable ID.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase", default)]
pub struct RetrievedDocument {
    /// Index that owns the document.
    pub index: String,
    /// ID of the retrieved document.
    pub id: String,
    /// Complete source JSON object returned by Elasticsearch.
    pub source: Value,
}

/// Input to the SearchDocuments operation.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase", default)]
pub struct SearchDocumentsInput {
    /// Concrete lowercase index name.
    pub index: String,
    /// Lucene query string, at most 4096 bytes.
    pub query: String,
    /// Maximum hits from 1 through 100. Zero selects ten.
    #[serde(skip_serializing_if = "is_zero")]
    pub size: i64,
    /// Zero-based offset in the 10000-hit window.
    #[serde(skip_serializing_if = "is_zero")]
    pub from: i64,
}

/// One search match.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase", default)]
pub struct SearchHit {
    /// Index that owns the matched document.
    pub index: String,
    /// Matched document ID.
    pub id: String,
    /// Optional relevance score.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub score: Option<f64>,
    /// Source JSON returned by the search.
    pub source: Value,
}

/// One complete page of search results.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase", default)]
pub struct SearchPage {
    /// Reported total hit count.
    pub total: i64,
    /// Exact count (eq) or lower bound (gte).
    pub relation: String,
    /// Hits in provider order. An empty page contains an empty list.
    pub hits: Vec<SearchHit>,
}
fn is_zero(value: &i64) -> bool {
    *value == 0
}

/// One concrete lowercase index.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct IndexNameInput {
    /// Exact index name.
    pub index: String,
}

/// Confirmed index creation or deletion.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct IndexResult {
    /// Index whose desired state was confirmed.
    pub index: String,
}

/// Request all accessible non-hidden indices.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct ListIndicesInput {}

/// Provider metadata for one index.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct IndexDetails {
    /// Exact index name.
    pub index: String,
    /// Settings, mappings, aliases and other provider metadata.
    pub metadata: Value,
}

/// Accessible non-hidden indices.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct IndexList {
    /// Entries ordered by index name.
    pub indices: Vec<IndexDetails>,
}
