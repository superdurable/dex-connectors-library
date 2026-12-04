// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::failure::DatabaseFailure;
use base64::{Engine, engine::general_purpose::STANDARD};
use chrono::{Duration, NaiveDate, NaiveDateTime, NaiveTime, Timelike};
use dex_connectors_sdk::FailureKind;
use mssql_tds::{
    connection::tds_client::{CursorColumn, ResultSet, TdsClient},
    datatypes::{
        column_values::{ColumnValues, SqlTime},
        sql_string::EncodingType,
        sqldatatypes::TdsDataType,
    },
    query::metadata::{ColumnMetadata, PlpEncoding},
};
use serde::{Deserialize, Serialize};
use serde_json::{Map, Value};
use std::collections::HashSet;

/// SQL Server column name and type in result order.
#[derive(Clone, Debug, Deserialize, PartialEq, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct Column {
    /// Alias or field name reported by SQL Server.
    pub name: String,
    /// SQL Server type name.
    pub type_name: String,
}

pub(crate) fn columns(metadata: &[ColumnMetadata]) -> Result<Vec<Column>, DatabaseFailure> {
    let mut names = HashSet::new();
    metadata
        .iter()
        .map(|column| {
            if column.column_name.is_empty() || !names.insert(&column.column_name) {
                return Err(DatabaseFailure::defect(
                    FailureKind::Validation,
                    "SQL Server result requires nonempty and unique column aliases",
                ));
            }
            Ok(Column {
                name: column.column_name.clone(),
                type_name: type_name(column)?,
            })
        })
        .collect()
}

fn type_name(column: &ColumnMetadata) -> Result<String, DatabaseFailure> {
    use TdsDataType::*;
    let name = match (column.data_type, column.type_info.length) {
        (IntN, 1) => "tinyint",
        (IntN, 2) => "smallint",
        (IntN, 4) => "int",
        (IntN, 8) => "bigint",
        (BitN, _) => "bit",
        (FltN, 4) => "real",
        (FltN, 8) => "float",
        (DateTimeN, 4) => "smalldatetime",
        (DateTimeN, 8) => "datetime",
        (MoneyN, 4) => "smallmoney",
        (MoneyN, 8) => "money",
        (Binary, _) => "binary",
        (Numeric | NumericN, _) => "decimal",
        (Udt, _) => {
            if let Some(udt) = column.type_info.udt_info() {
                return Ok(udt.type_name().to_ascii_uppercase());
            }
            "udt"
        }
        (data_type, _) => data_type
            .get_meta_type_name()
            .map_err(|_| DatabaseFailure::protocol())?,
    };
    Ok(name.to_ascii_uppercase())
}

pub(crate) async fn row(
    client: &mut TdsClient,
    columns: &[Column],
    mut available: usize,
) -> Result<Option<Map<String, Value>>, DatabaseFailure> {
    let mut row = Map::new();
    for (index, column) in columns.iter().enumerate() {
        available = match available.checked_sub(
            encoded_size(&Value::String(column.name.clone()))? + 1 + usize::from(index > 0),
        ) {
            Some(available) => available,
            None => return Ok(None),
        };
        let result = client
            .read_row_column(index)
            .await
            .map_err(|error| DatabaseFailure::from_driver(&error, false))?;
        let value = match result {
            CursorColumn::Value {
                value,
                variant_base,
            } => {
                if variant_base.is_some() && value != ColumnValues::Null {
                    return Err(DatabaseFailure::protocol());
                }
                decode(value)?
            }
            CursorColumn::PlpStreaming { .. } => {
                let metadata = &client.get_metadata()[index];
                match read_plp(
                    client,
                    metadata.plp_encoding(),
                    metadata.get_collation(),
                    metadata.data_type == TdsDataType::Xml,
                    available,
                )
                .await?
                {
                    Some(value) => value,
                    None => return Ok(None),
                }
            }
            CursorColumn::AlreadyConsumed | CursorColumn::RowEnded => {
                return Err(DatabaseFailure::protocol());
            }
        };
        available = match available.checked_sub(encoded_size(&value)?) {
            Some(available) => available,
            None => return Ok(None),
        };
        row.insert(column.name.clone(), value);
    }
    Ok(Some(row))
}

pub(crate) fn encoded_size(value: &Value) -> Result<usize, DatabaseFailure> {
    serde_json::to_vec(value)
        .map(|encoded| encoded.len())
        .map_err(|_| DatabaseFailure::protocol())
}

async fn read_plp(
    client: &mut TdsClient,
    encoding: Option<PlpEncoding>,
    collation: Option<mssql_tds::token::tokens::SqlCollation>,
    is_xml: bool,
    available: usize,
) -> Result<Option<Value>, DatabaseFailure> {
    let encoding = encoding.ok_or_else(DatabaseFailure::protocol)?;
    let maximum = match encoding {
        PlpEncoding::Utf16Text => available * 2 + 2,
        PlpEncoding::Binary => available / 4 * 3,
        PlpEncoding::Utf8Text | PlpEncoding::SingleByteText => available,
    };
    let mut bytes = Vec::new();
    let mut chunk = [0; 8192];
    loop {
        let chunk_limit = chunk.len().min(maximum - bytes.len() + 1);
        let result = client
            .read_active_plp_chunk(&mut chunk[..chunk_limit])
            .await
            .map_err(|error| DatabaseFailure::from_driver(&error, false))?;
        if result.read > maximum - bytes.len()
            || result.known_total.is_some_and(|size| size > maximum as u64)
        {
            return Ok(None);
        }
        bytes.extend_from_slice(&chunk[..result.read]);
        if result.reached_end {
            break;
        }
    }
    let result = match encoding {
        PlpEncoding::Binary => STANDARD.encode(bytes),
        PlpEncoding::Utf8Text => decode_text(&bytes, EncodingType::Utf8)?,
        PlpEncoding::Utf16Text => {
            let bytes = if is_xml {
                bytes.strip_prefix(&[0xff, 0xfe]).unwrap_or(&bytes)
            } else {
                &bytes
            };
            decode_text(bytes, EncodingType::Utf16)?
        }
        PlpEncoding::SingleByteText => decode_text(
            &bytes,
            EncodingType::LcidBased(collation.ok_or_else(DatabaseFailure::protocol)?),
        )?,
    };
    Ok(Some(Value::String(result)))
}

fn decode_text(bytes: &[u8], encoding: EncodingType) -> Result<String, DatabaseFailure> {
    let encoding = encoding
        .resolved_encoding()
        .ok_or_else(DatabaseFailure::protocol)?;
    let (text, had_errors) = encoding.decode_without_bom_handling(bytes);
    if had_errors {
        return Err(DatabaseFailure::protocol());
    }
    Ok(text.into_owned())
}

fn decode(value: ColumnValues) -> Result<Value, DatabaseFailure> {
    use ColumnValues::*;
    Ok(match value {
        Null => Value::Null,
        TinyInt(value) => Value::from(value),
        SmallInt(value) => Value::from(value),
        Int(value) => Value::from(value),
        BigInt(value) => Value::String(value.to_string()),
        Bit(value) => Value::from(value),
        Real(value) if value.is_finite() => Value::Number(
            value
                .to_string()
                .parse()
                .map_err(|_| DatabaseFailure::protocol())?,
        ),
        Float(value) if value.is_finite() => Value::from(value),
        Decimal(value) | Numeric(value) => Value::String(value.to_string()),
        SmallMoney(value) => Value::String(money(value.int_val.into())),
        Money(value) => Value::String(money(
            (i64::from(value.msb_part) << 32) | i64::from(value.lsb_part as u32),
        )),
        String(value) => {
            let (bytes, encoding) = value.into_parts();
            Value::String(decode_text(&bytes, encoding)?)
        }
        Xml(value) => Value::String(decode_text(
            value
                .bytes
                .strip_prefix(&[0xff, 0xfe])
                .unwrap_or(&value.bytes),
            EncodingType::Utf16,
        )?),
        Json(value) => Value::String(
            std::string::String::from_utf8(value.bytes).map_err(|_| DatabaseFailure::protocol())?,
        ),
        Bytes(value) => Value::String(STANDARD.encode(value)),
        Uuid(value) => Value::String(value.to_string()),
        Date(value) => Value::String(date(1, value.get_days().into())?.to_string()),
        Time(value) => Value::String(iso_time(tds_time_nanos(value)?)?),
        DateTime(value) => Value::String(format!(
            "{}T{}",
            date(1900, value.days.into())?,
            iso_time((u64::from(value.time) * 1000 + 150) / 300 * 1_000_000)?
        )),
        SmallDateTime(value) => Value::String(format!(
            "{}T{}",
            date(1900, value.days.into())?,
            iso_time(u64::from(value.time) * 60_000_000_000)?
        )),
        DateTime2(value) => Value::String(format!(
            "{}T{}",
            date(1, value.days.into())?,
            iso_time(tds_time_nanos(value.time)?)?
        )),
        DateTimeOffset(value) => {
            let timestamp = NaiveDateTime::new(
                date(1, value.datetime2.days.into())?,
                time(tds_time_nanos(value.datetime2.time)?)?,
            )
            .checked_add_signed(Duration::minutes(value.offset.into()))
            .ok_or_else(DatabaseFailure::protocol)?;
            let zone = if value.offset == 0 {
                "Z".into()
            } else {
                let minutes = value.offset.unsigned_abs();
                format!(
                    "{}{:02}:{:02}",
                    if value.offset < 0 { '-' } else { '+' },
                    minutes / 60,
                    minutes % 60
                )
            };
            Value::String(format!(
                "{}T{}{}",
                timestamp.date(),
                iso_time(
                    u64::from(timestamp.time().num_seconds_from_midnight()) * 1_000_000_000
                        + u64::from(timestamp.time().nanosecond())
                )?,
                zone
            ))
        }
        _ => return Err(DatabaseFailure::protocol()),
    })
}

fn money(value: i64) -> String {
    let magnitude = value.unsigned_abs();
    format!(
        "{}{}.{:04}",
        if value < 0 { "-" } else { "" },
        magnitude / 10000,
        magnitude % 10000
    )
}

fn date(base_year: i32, days: i64) -> Result<NaiveDate, DatabaseFailure> {
    NaiveDate::from_ymd_opt(base_year, 1, 1)
        .and_then(|date| date.checked_add_signed(Duration::days(days)))
        .ok_or_else(DatabaseFailure::protocol)
}

fn tds_time_nanos(value: SqlTime) -> Result<u64, DatabaseFailure> {
    // mssql-tds 0.5 returns 100ns ticks from its decoder despite the field name.
    value
        .time_nanoseconds
        .checked_mul(100)
        .ok_or_else(DatabaseFailure::protocol)
}

fn time(nanoseconds: u64) -> Result<NaiveTime, DatabaseFailure> {
    let seconds =
        u32::try_from(nanoseconds / 1_000_000_000).map_err(|_| DatabaseFailure::protocol())?;
    NaiveTime::from_num_seconds_from_midnight_opt(seconds, (nanoseconds % 1_000_000_000) as u32)
        .ok_or_else(DatabaseFailure::protocol)
}

fn iso_time(nanoseconds: u64) -> Result<String, DatabaseFailure> {
    if nanoseconds.is_multiple_of(1_000_000_000) {
        return Ok(time(nanoseconds)?.format("%H:%M:%S").to_string());
    }
    Ok(time(nanoseconds)?
        .format("%H:%M:%S%.9f")
        .to_string()
        .trim_end_matches('0')
        .into())
}
