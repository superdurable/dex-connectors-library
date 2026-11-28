// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{models::*, provider_fields::MetadataFields};
fn metadata_rows(body: &[u8]) -> Option<Vec<MetadataFields>> {
    let wire: MetadataFields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let data = wire.optional::<Vec<MetadataFields>>("data").ok()??;
    let count = wire.optional::<i64>("rows").ok()?.unwrap_or_default();
    if data.len() > 101 || count != data.len() as i64 {
        return None;
    }
    Some(data)
}
fn row_text(row: &MetadataFields, key: &str) -> Option<String> {
    row.optional::<String>(key)
        .ok()?
        .filter(|value| !value.is_empty())
}
fn names(body: &[u8]) -> Option<(Vec<String>, bool)> {
    let rows = metadata_rows(body)?;
    let has_more = rows.len() > 100;
    let mut names = Vec::new();
    for row in rows {
        let name = row_text(&row, "name")?;
        if names.len() < 100 {
            names.push(name);
        }
    }
    Some((names, has_more))
}
pub(super) fn databases(body: &[u8]) -> Option<DatabasesPage> {
    let (names, has_more) = names(body)?;
    Some(DatabasesPage { names, has_more })
}
pub(super) fn tables(body: &[u8], database: &str) -> Option<TablesPage> {
    let (names, has_more) = names(body)?;
    Some(TablesPage {
        database: database.into(),
        names,
        has_more,
    })
}
pub(super) fn columns(body: &[u8], input: &ListColumnsInput) -> Option<ColumnsPage> {
    let rows = metadata_rows(body)?;
    let has_more = rows.len() > 100;
    let mut columns = Vec::new();
    for row in rows {
        let name = row_text(&row, "name")?;
        let column_type = row_text(&row, "type")?;
        if columns.len() < 100 {
            columns.push(Column { name, column_type });
        }
    }
    Some(ColumnsPage {
        database: input.database.clone(),
        table: input.table.clone(),
        columns,
        has_more,
    })
}
