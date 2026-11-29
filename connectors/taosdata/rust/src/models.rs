// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};
/// Empty input to the fixed database metadata query.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct ListDatabasesInput {}
/// One database in the authenticated Cloud instance.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct DatabaseMetadata {
    /// Database name.
    pub name: String,
    /// Number of tables in the database.
    pub table_count: i64,
    /// Provider's database status.
    pub status: String,
}
/// Accessible database metadata in provider order.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct ListDatabasesOutput {
    /// Metadata rows returned by the query.
    pub databases: Vec<DatabaseMetadata>,
}
