// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{DatabaseMetadata, ListDatabasesOutput, provider_fields::MetadataFields};
use serde_json::value::RawValue;
type Matrix = Vec<Option<Vec<Box<RawValue>>>>;

pub(super) fn decode(
    body: &[u8],
    origin: &str,
    token: &str,
) -> Result<Option<ListDatabasesOutput>, ()> {
    let fields: MetadataFields =
        serde_json::from_str(&String::from_utf8_lossy(body)).map_err(|_| ())?;
    let code = fields.optional::<i64>("code").map_err(|_| ())?.unwrap_or(0);
    fields.optional::<String>("desc").map_err(|_| ())?;
    let columns = fields
        .optional::<Matrix>("column_meta")
        .map_err(|_| ())?
        .unwrap_or_default();
    let rows = fields.optional::<i64>("rows").map_err(|_| ())?.unwrap_or(0);
    let data = fields
        .optional::<Matrix>("data")
        .map_err(|_| ())?
        .unwrap_or_default();
    if code != 0 {
        return Ok(None);
    }
    if usize::try_from(rows) != Ok(data.len()) || columns.len() != 3 {
        return Err(());
    }
    for (col, expected) in columns.iter().zip(["name", "ntables", "status"]) {
        let value = col.as_ref().and_then(|c| c.first()).ok_or(())?;
        if serde_json::from_str::<String>(value.get()).map_err(|_| ())? != expected {
            return Err(());
        }
    }
    let mut databases = Vec::with_capacity(data.len());
    for row in data {
        let row = row.ok_or(())?;
        let [name, count, status] = row.as_slice() else {
            return Err(());
        };
        let name: String = serde_json::from_str(name.get()).map_err(|_| ())?;
        let status: String = serde_json::from_str(status.get()).map_err(|_| ())?;
        let table_count = serde_json::from_str::<Option<i64>>(count.get())
            .map_err(|_| ())?
            .unwrap_or(0);
        if name.is_empty()
            || name.len() > 256
            || status.is_empty()
            || status.len() > 64
            || table_count < 0
            || name.contains(token)
            || status.contains(token)
            || status.contains(origin)
            || name.contains(origin)
        {
            return Err(());
        }
        databases.push(DatabaseMetadata {
            name,
            status,
            table_count,
        });
    }
    Ok(Some(ListDatabasesOutput { databases }))
}
