// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::failure::DatabaseFailure;
use base64::{Engine, engine::general_purpose::STANDARD};
use chrono::NaiveDate;
use dex_connectors_sdk::FailureKind;
use mysql_async::{Column as WireColumn, Row, Value as MySqlValue};
use mysql_common::constants::{ColumnFlags, ColumnType::*};
use serde::{Deserialize, Serialize};
use serde_json::{Map, Value};
use std::collections::HashSet;

/// Alias and MySQL type name for a result column.
#[derive(Clone, Debug, Deserialize, Eq, PartialEq, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct Column {
    /// Alias returned by the server.
    pub name: String,
    /// Wire type such as DECIMAL or UNSIGNED BIGINT.
    pub type_name: String,
}

pub(crate) fn columns(wire: &[WireColumn]) -> Result<Vec<Column>, DatabaseFailure> {
    let mut seen = HashSet::new();
    wire.iter()
        .map(|column| {
            let name =
                std::str::from_utf8(column.name_ref()).map_err(|_| DatabaseFailure::protocol())?;
            if !seen.insert(name) {
                return Err(DatabaseFailure::defect(
                    FailureKind::Validation,
                    "MySQL result requires unique column aliases",
                ));
            }
            Ok(Column {
                name: name.to_owned(),
                type_name: type_name(column).to_owned(),
            })
        })
        .collect()
}

pub(crate) fn decode_row(
    columns: &[Column],
    row: Row,
) -> Result<Map<String, Value>, DatabaseFailure> {
    if row.len() != columns.len() {
        return Err(DatabaseFailure::protocol());
    }
    let wire_columns = row.columns();
    columns
        .iter()
        .zip(row.unwrap())
        .zip(wire_columns.iter())
        .map(|((column, value), wire)| {
            decode_value(&column.type_name, value, wire.decimals())
                .map(|value| (column.name.clone(), value))
                .ok_or_else(DatabaseFailure::protocol)
        })
        .collect()
}

fn type_name(column: &WireColumn) -> &'static str {
    let unsigned = column.flags().contains(ColumnFlags::UNSIGNED_FLAG);
    let binary = column.character_set() == 63;
    match column.column_type() {
        MYSQL_TYPE_TINY if unsigned => "UNSIGNED TINYINT",
        MYSQL_TYPE_SHORT if unsigned => "UNSIGNED SMALLINT",
        MYSQL_TYPE_INT24 if unsigned => "UNSIGNED MEDIUMINT",
        MYSQL_TYPE_LONG if unsigned => "UNSIGNED INT",
        MYSQL_TYPE_LONGLONG if unsigned => "UNSIGNED BIGINT",
        MYSQL_TYPE_TINY => "TINYINT",
        MYSQL_TYPE_SHORT => "SMALLINT",
        MYSQL_TYPE_INT24 => "MEDIUMINT",
        MYSQL_TYPE_LONG => "INT",
        MYSQL_TYPE_LONGLONG => "BIGINT",
        MYSQL_TYPE_YEAR => "YEAR",
        MYSQL_TYPE_DECIMAL | MYSQL_TYPE_NEWDECIMAL => "DECIMAL",
        MYSQL_TYPE_FLOAT => "FLOAT",
        MYSQL_TYPE_DOUBLE => "DOUBLE",
        MYSQL_TYPE_NULL => "NULL",
        MYSQL_TYPE_BIT => "BIT",
        MYSQL_TYPE_JSON => "JSON",
        MYSQL_TYPE_DATE | MYSQL_TYPE_NEWDATE => "DATE",
        MYSQL_TYPE_TIME | MYSQL_TYPE_TIME2 => "TIME",
        MYSQL_TYPE_DATETIME | MYSQL_TYPE_DATETIME2 => "DATETIME",
        MYSQL_TYPE_TIMESTAMP | MYSQL_TYPE_TIMESTAMP2 => "TIMESTAMP",
        MYSQL_TYPE_STRING if column.flags().contains(ColumnFlags::ENUM_FLAG) => "ENUM",
        MYSQL_TYPE_STRING if column.flags().contains(ColumnFlags::SET_FLAG) => "SET",
        MYSQL_TYPE_STRING if binary => "BINARY",
        MYSQL_TYPE_STRING => "CHAR",
        MYSQL_TYPE_VARCHAR | MYSQL_TYPE_VAR_STRING if binary => "VARBINARY",
        MYSQL_TYPE_VARCHAR | MYSQL_TYPE_VAR_STRING => "VARCHAR",
        MYSQL_TYPE_ENUM => "ENUM",
        MYSQL_TYPE_SET => "SET",
        MYSQL_TYPE_TINY_BLOB if binary => "TINYBLOB",
        MYSQL_TYPE_MEDIUM_BLOB if binary => "MEDIUMBLOB",
        MYSQL_TYPE_LONG_BLOB if binary => "LONGBLOB",
        MYSQL_TYPE_BLOB if binary => "BLOB",
        MYSQL_TYPE_TINY_BLOB => "TINYTEXT",
        MYSQL_TYPE_MEDIUM_BLOB => "MEDIUMTEXT",
        MYSQL_TYPE_LONG_BLOB => "LONGTEXT",
        MYSQL_TYPE_BLOB => "TEXT",
        MYSQL_TYPE_GEOMETRY => "GEOMETRY",
        MYSQL_TYPE_VECTOR => "VECTOR",
        _ => "",
    }
}

fn decode_value(kind: &str, value: MySqlValue, precision: u8) -> Option<Value> {
    Some(match value {
        MySqlValue::NULL => Value::Null,
        MySqlValue::Int(value) if kind == "BIGINT" => Value::String(value.to_string()),
        MySqlValue::UInt(value) if kind == "UNSIGNED BIGINT" => Value::String(value.to_string()),
        MySqlValue::Int(value) if kind == "UNSIGNED BIGINT" && value >= 0 => {
            Value::String(value.to_string())
        }
        MySqlValue::Int(value) => value.into(),
        MySqlValue::UInt(value) => value.into(),
        MySqlValue::Float(value) => {
            serde_json::Number::from_f64(value.to_string().parse().ok()?)?.into()
        }
        MySqlValue::Double(value) => serde_json::Number::from_f64(value)?.into(),
        MySqlValue::Bytes(bytes) => match kind {
            "BINARY" | "VARBINARY" | "TINYBLOB" | "BLOB" | "MEDIUMBLOB" | "LONGBLOB"
            | "GEOMETRY" | "VECTOR" => Value::String(STANDARD.encode(bytes)),
            "BIT" => {
                let number = bytes.iter().try_fold(0u64, |number, byte| {
                    number.checked_mul(256)?.checked_add(u64::from(*byte))
                })?;
                Value::String(number.to_string())
            }
            "JSON" => serde_json::from_slice(&bytes).ok()?,
            "DECIMAL" => {
                let text = String::from_utf8(bytes).ok()?;
                if !is_decimal(&text) {
                    return None;
                }
                Value::String(text)
            }
            _ => Value::String(String::from_utf8(bytes).ok()?),
        },
        MySqlValue::Date(year, month, day, hour, minute, second, microseconds) => {
            let date = format!("{year:04}-{month:02}-{day:02}");
            if kind == "DATE" {
                return Some(Value::String(date));
            }
            let time = format!("{hour:02}:{minute:02}:{second:02}");
            let valid = NaiveDate::from_ymd_opt(i32::from(year), u32::from(month), u32::from(day))
                .and_then(|date| {
                    date.and_hms_micro_opt(
                        u32::from(hour),
                        u32::from(minute),
                        u32::from(second),
                        microseconds,
                    )
                })
                .is_some()
                && year > 0;
            let fractional = fraction(microseconds, precision, valid)?;
            let separator = if valid { 'T' } else { ' ' };
            let zone = if valid && kind == "TIMESTAMP" {
                "Z"
            } else {
                ""
            };
            Value::String(format!("{date}{separator}{time}{fractional}{zone}"))
        }
        MySqlValue::Time(negative, days, hour, minute, second, microseconds) => {
            let hours = u64::from(days) * 24 + u64::from(hour);
            if hours > 838 || minute > 59 || second > 59 {
                return None;
            }
            let sign = if negative { "-" } else { "" };
            let fractional = fraction(microseconds, precision, false)?;
            Value::String(format!(
                "{sign}{hours:02}:{minute:02}:{second:02}{fractional}"
            ))
        }
    })
}

fn fraction(microseconds: u32, precision: u8, trim: bool) -> Option<String> {
    if precision > 6 || microseconds > 999_999 {
        return None;
    }
    if precision == 0 {
        return Some(String::new());
    }
    let padded = format!("{microseconds:06}");
    let digits = &padded[..usize::from(precision)];
    let digits = if trim {
        digits.trim_end_matches('0')
    } else {
        digits
    };
    Some(if digits.is_empty() {
        String::new()
    } else {
        format!(".{digits}")
    })
}

fn is_decimal(text: &str) -> bool {
    let unsigned = text.strip_prefix('-').unwrap_or(text);
    let digits = |value: &str| !value.is_empty() && value.bytes().all(|byte| byte.is_ascii_digit());
    match unsigned.split_once('.') {
        Some((integer, fractional)) => digits(integer) && digits(fractional),
        None => digits(unsigned),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn rejects_malformed_wire_values() {
        assert!(decode_value("VARCHAR", MySqlValue::Bytes(vec![0xff]), 0).is_none());
        assert!(decode_value("JSON", MySqlValue::Bytes(b"{broken".to_vec()), 0).is_none());
        assert!(decode_value("DECIMAL", MySqlValue::Bytes(b"1E10".to_vec()), 0).is_none());
        assert!(decode_value("DOUBLE", MySqlValue::Double(f64::INFINITY), 0).is_none());
    }
}
