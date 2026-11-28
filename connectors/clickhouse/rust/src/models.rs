// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// ListDatabasesInput requests the first bounded metadata page.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListDatabasesInput {}

/// ListTablesInput selects the non-secret ClickHouse database to inspect.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListTablesInput {
    /// Database is the exact database name shown by SHOW DATABASES.
    pub database: String,
}

/// ListColumnsInput identifies one ClickHouse table without exposing SQL.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListColumnsInput {
    /// Database is the exact database name shown by SHOW DATABASES.
    pub database: String,
    /// Table is the exact table name shown by SHOW TABLES.
    pub table: String,
}

/// Column describes one table column.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct Column {
    /// Name is the provider column name.
    pub name: String,
    /// Type is the provider column type expression.
    #[serde(rename = "type")]
    pub column_type: String,
}

/// DatabasesPage contains at most 100 sorted database names.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct DatabasesPage {
    /// Names contains the first 100 database names.
    pub names: Vec<String>,
    /// HasMore indicates that another database exists after this page.
    pub has_more: bool,
}

/// TablesPage contains at most 100 sorted table names.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct TablesPage {
    /// Database is the database that was inspected.
    pub database: String,
    /// Names contains the first 100 table names in sorted order.
    pub names: Vec<String>,
    /// HasMore reports whether another table was present after the first 100.
    pub has_more: bool,
}

/// ColumnsPage contains at most 100 columns in table position order.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ColumnsPage {
    /// Database is the inspected database.
    pub database: String,
    /// Table is the inspected table.
    pub table: String,
    /// Columns are the first 100 column definitions.
    pub columns: Vec<Column>,
    /// HasMore indicates that another column exists after this page.
    pub has_more: bool,
}
