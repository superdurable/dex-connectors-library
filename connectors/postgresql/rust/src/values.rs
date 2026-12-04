// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{failure::DatabaseFailure, session::Results};
use base64::{Engine, engine::general_purpose::STANDARD};
use chrono::{NaiveDateTime, SecondsFormat};
use pq_sys::ExecStatusType::*;
use serde::{Deserialize, Serialize};
use serde_json::{Map, Value};

/// PostgreSQL result column in statement order.
#[derive(Clone, Debug, Deserialize, Eq, PartialEq, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct Column {
    /// Column name reported by the server.
    pub name: String,
    /// Built-in type name. Empty for types outside the connector's known catalog.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub type_name: String,
    /// Server type OID. Look up an unfamiliar OID in pg_type.
    pub type_oid: u32,
}

impl Column {
    pub(crate) fn new(name: &str, type_oid: u32) -> Self {
        let type_name = match type_oid {
            16 => "bool",
            17 => "bytea",
            18 => "char",
            19 => "name",
            20 => "int8",
            21 => "int2",
            23 => "int4",
            25 => "text",
            26 => "oid",
            114 => "json",
            142 => "xml",
            650 => "cidr",
            700 => "float4",
            701 => "float8",
            790 => "money",
            829 => "macaddr",
            869 => "inet",
            1042 => "bpchar",
            1043 => "varchar",
            1082 => "date",
            1083 => "time",
            1114 => "timestamp",
            1184 => "timestamptz",
            1186 => "interval",
            1266 => "timetz",
            1560 => "bit",
            1562 => "varbit",
            1700 => "numeric",
            2950 => "uuid",
            3802 => "jsonb",
            4072 => "jsonpath",
            _ => "",
        };
        Self {
            name: name.into(),
            type_name: type_name.into(),
            type_oid,
        }
    }
}

pub(crate) struct BoundedRows {
    pub(crate) rows: Vec<Map<String, Value>>,
    pub(crate) command: Option<CommandCompletion>,
}

pub(crate) struct CommandCompletion {
    pub(crate) name: String,
    pub(crate) rows_affected: i64,
}

impl BoundedRows {
    pub(crate) fn read(
        mut results: Results<'_>,
        columns: &[Column],
        max_rows: usize,
        max_bytes: usize,
    ) -> Result<Self, DatabaseFailure> {
        let mut rows = Vec::new();
        let mut encoded_bytes = 2;
        loop {
            let result = results.next()?.ok_or_else(DatabaseFailure::transport)?;
            match result.status() {
                PGRES_COMMAND_OK | PGRES_TUPLES_OK => {
                    if results.next()?.is_some() {
                        return Err(DatabaseFailure::invalid_response());
                    }
                    let tag = result
                        .command_tag()
                        .ok_or_else(DatabaseFailure::invalid_response)?;
                    let name = tag
                        .trim_end_matches(|character: char| {
                            character.is_ascii_digit() || character == ' '
                        })
                        .to_owned();
                    let rows_affected = result
                        .rows_affected()
                        .ok_or_else(DatabaseFailure::invalid_response)?;
                    return Ok(Self {
                        rows,
                        command: Some(CommandCompletion {
                            name,
                            rows_affected,
                        }),
                    });
                }
                PGRES_SINGLE_TUPLE if rows.len() == max_rows => {
                    return Ok(Self {
                        rows,
                        command: None,
                    });
                }
                PGRES_SINGLE_TUPLE => {}
                _ => return Err(DatabaseFailure::invalid_response()),
            }
            if result.column_count() as usize != columns.len() {
                return Err(DatabaseFailure::invalid_response());
            }
            // DataRow has a field count and a four-byte length per column.
            let mut wire_bytes = 2 + 4 * columns.len();
            let mut row = Map::new();
            for (index, column) in columns.iter().enumerate() {
                let value = match result.single_row_value(index as i32) {
                    None => Value::Null,
                    Some(bytes) => {
                        wire_bytes += bytes.len();
                        if wire_bytes > max_bytes + (64 << 10) {
                            return Ok(Self {
                                rows,
                                command: None,
                            });
                        }
                        let text = std::str::from_utf8(bytes)
                            .map_err(|_| DatabaseFailure::invalid_response())?;
                        decode(column.type_oid, text)
                            .ok_or_else(DatabaseFailure::invalid_response)?
                    }
                };
                row.insert(column.name.clone(), value);
            }
            let encoded =
                serde_json::to_string(&row).map_err(|_| DatabaseFailure::invalid_response())?;
            encoded_bytes += 1 + go_json_size(&encoded);
            if encoded_bytes > max_bytes {
                return Ok(Self {
                    rows,
                    command: None,
                });
            }
            rows.push(row);
        }
    }
}

fn decode(type_oid: u32, text: &str) -> Option<Value> {
    match type_oid {
        16 => match text {
            "t" => Some(Value::Bool(true)),
            "f" => Some(Value::Bool(false)),
            _ => None,
        },
        21 | 23 => Some(Value::from(text.parse::<i32>().ok()?)),
        20 => {
            let digits = text.strip_prefix('-').unwrap_or(text);
            (!digits.is_empty() && digits.bytes().all(|byte| byte.is_ascii_digit()))
                .then(|| Value::String(text.into()))
        }
        1700 => {
            if !matches!(text, "NaN" | "Infinity" | "-Infinity") {
                serde_json::from_str::<serde_json::Number>(text).ok()?;
            }
            Some(Value::String(text.into()))
        }
        700 | 701 => match text {
            "NaN" | "Infinity" | "-Infinity" => Some(Value::String(text.into())),
            _ => serde_json::Number::from_f64(text.parse::<f64>().ok()?).map(Value::Number),
        },
        17 => {
            let bytes = hex::decode(text.strip_prefix(r"\x")?).ok()?;
            Some(Value::String(STANDARD.encode(bytes)))
        }
        114 | 3802 => serde_json::from_str(text).ok(),
        1114 | 1184 => timestamp(text, type_oid == 1184).map(Value::String),
        _ => Some(Value::String(text.into())),
    }
}

fn timestamp(text: &str, utc: bool) -> Option<String> {
    if matches!(text, "infinity" | "-infinity")
        || text.ends_with(" BC")
        || text.find('-').is_some_and(|year_digits| year_digits > 4)
    {
        return Some(text.into());
    }
    let text = if utc { text.strip_suffix("+00")? } else { text };
    let parsed = NaiveDateTime::parse_from_str(text, "%Y-%m-%d %H:%M:%S%.f").ok()?;
    let timestamp = parsed
        .and_utc()
        .to_rfc3339_opts(SecondsFormat::AutoSi, true);
    let (date_time, _) = timestamp.rsplit_once('Z')?;
    let date_time = if date_time.contains('.') {
        date_time.trim_end_matches('0').trim_end_matches('.')
    } else {
        date_time
    };
    Some(if utc {
        format!("{date_time}Z")
    } else {
        date_time.into()
    })
}

fn go_json_size(encoded: &str) -> usize {
    // Go's JSON encoder also escapes characters HTML and JavaScript treat specially.
    encoded.len()
        + encoded
            .chars()
            .map(|character| match character {
                '<' | '>' | '&' => 5,
                '\u{2028}' | '\u{2029}' => 3,
                _ => 0,
            })
            .sum::<usize>()
}
