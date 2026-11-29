// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};
use serde_json::value::RawValue;

/// List one page of accessible documents.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct ListDocsInput {
    /// Maximum page size, from zero (provider default) to 500.
    #[serde(default, skip_serializing_if = "uses_default_limit")]
    pub limit: i64,
    /// Opaque pagination token. Blank starts at the first page.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub page_token: String,
}

/// Read one document identity.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct GetDocInput {
    /// Document identifier.
    #[serde(default)]
    pub doc_id: String,
}

/// List one page of tables in a document.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct ListTablesInput {
    /// Document identifier.
    #[serde(default)]
    pub doc_id: String,
    /// Maximum page size, from zero (provider default) to 500.
    #[serde(default, skip_serializing_if = "uses_default_limit")]
    pub limit: i64,
    /// Opaque pagination token. Blank starts at the first page.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub page_token: String,
}

/// Read one table identity.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct GetTableInput {
    /// Document identifier.
    #[serde(default)]
    pub doc_id: String,
    /// Table or view identifier.
    #[serde(default)]
    pub table_id: String,
}

/// List one page of table columns.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct ListColumnsInput {
    /// Document identifier.
    #[serde(default)]
    pub doc_id: String,
    /// Table or view identifier.
    #[serde(default)]
    pub table_id: String,
    /// Maximum page size, from zero (provider default) to 500.
    #[serde(default, skip_serializing_if = "uses_default_limit")]
    pub limit: i64,
    /// Opaque pagination token. Blank starts at the first page.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub page_token: String,
}

/// Read one page of table rows.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct ListRowsInput {
    /// Document identifier.
    #[serde(default)]
    pub doc_id: String,
    /// Table or view identifier.
    #[serde(default)]
    pub table_id: String,
    /// Maximum page size, from zero (provider default) to 500.
    #[serde(default, skip_serializing_if = "uses_default_limit")]
    pub limit: i64,
    /// Opaque pagination token. Blank starts at the first page.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub page_token: String,
}

/// Read one table row.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct GetRowInput {
    /// Document identifier.
    #[serde(default)]
    pub doc_id: String,
    /// Table or view identifier.
    #[serde(default)]
    pub table_id: String,
    /// Row identifier.
    #[serde(default)]
    pub row_id: String,
}

/// Identity and display name of a Coda doc.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct Doc {
    /// Stable Coda identifier.
    pub id: String,
    /// Provider display name.
    pub name: String,
}

/// One page of doc identities.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct DocsPage {
    /// Provider identities in page order.
    pub items: Vec<Doc>,
    /// Opaque next page token. Blank marks the final page.
    pub next_page_token: String,
}

/// Identity and display name of a Coda table.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct Table {
    /// Stable Coda identifier.
    pub id: String,
    /// Provider display name.
    pub name: String,
}

/// One page of table identities.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct TablesPage {
    /// Provider identities in page order.
    pub items: Vec<Table>,
    /// Opaque next page token. Blank marks the final page.
    pub next_page_token: String,
}

/// Identity and display name of a Coda column.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct Column {
    /// Stable Coda identifier.
    pub id: String,
    /// Provider display name.
    pub name: String,
}

/// One page of column identities.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct ColumnsPage {
    /// Provider identities in page order.
    pub items: Vec<Column>,
    /// Opaque next page token. Blank marks the final page.
    pub next_page_token: String,
}

/// Complete Coda row response.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct ListRowsOutput {
    /// Complete provider JSON. Null on a failure branch.
    pub data: Option<Box<RawValue>>,
}

/// Complete Coda row response.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct GetRowOutput {
    /// Complete provider JSON. Null on a failure branch.
    pub data: Option<Box<RawValue>>,
}

fn uses_default_limit(limit: &i64) -> bool {
    *limit == 0
}
