// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use base64::{Engine, engine::general_purpose::STANDARD};
use chrono::{DateTime, Datelike, FixedOffset};
use serde::{Deserialize, Serialize};
use serde_json::{Number, Value, json};
use std::io;

const MAX_PARAMETER_BYTES: usize = 16 << 20;

/// A positional Snowflake binding, encoded as a JSON primitive or an explicitly typed value.
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(untagged)]
pub enum StatementParameter {
    /// A boolean, mapped to BOOLEAN.
    Boolean(bool),
    /// A JSON number, mapped to FIXED for integers and REAL for finite floating-point values.
    Number(Number),
    /// Text, mapped to TEXT.
    Text(String),
    /// An exact decimal, base64 binary value, JSON value, or timestamp.
    Typed(TypedParameter),
    /// SQL NULL.
    Null,
}

/// Values requiring an explicit type to preserve their encoding in persisted Step inputs.
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(tag = "type", content = "value", rename_all = "camelCase")]
pub enum TypedParameter {
    /// Exact decimal text, mapped to TEXT for conversion by a SQL cast.
    Decimal(String),
    /// Standard base64 binary input, bound as BINARY.
    Binary(String),
    /// JSON value sent as text, for use with PARSE_JSON.
    Json(Value),
    /// RFC 3339 input, bound as TIMESTAMP_TZ.
    Timestamp(DateTime<FixedOffset>),
}

pub(crate) fn encode_bindings(
    statement: &str,
    parameters: &[StatementParameter],
) -> Result<serde_json::Map<String, Value>, io::Error> {
    if statement.trim().is_empty()
        || statement.len() > 1 << 20
        || statement.contains('\0')
        || parameters.len() > 10_000
    {
        return Err(invalid("invalid statement text or parameter count"));
    }
    if count_placeholders(statement.as_bytes())? != parameters.len() {
        return Err(invalid(
            "statement placeholder count differs from bound parameter count",
        ));
    }
    let mut bindings = serde_json::Map::new();
    let mut encoded_bytes = 0;
    for (index, parameter) in parameters.iter().enumerate() {
        let (kind, value) = encode(parameter)?;
        if let Some(value) = &value {
            encoded_bytes += value.len();
            if encoded_bytes > MAX_PARAMETER_BYTES {
                return Err(invalid("parameters exceed 16777216 bytes combined"));
            }
        }
        bindings.insert((index + 1).to_string(), json!({"type":kind,"value":value}));
    }
    Ok(bindings)
}

fn count_placeholders(statement: &[u8]) -> Result<usize, io::Error> {
    let mut count = 0;
    let mut cursor = 0;
    while cursor < statement.len() {
        let remaining = &statement[cursor..];
        match remaining {
            [b'?', ..] => count += 1,
            [quote @ (b'\'' | b'"'), ..] => cursor += quoted_end(remaining, *quote)?,
            [b'$' | b'/', ..] if remaining.starts_with(b"$$") || remaining.starts_with(b"/*") => {
                let end = if remaining[0] == b'$' { b"$$" } else { b"*/" };
                let offset = remaining[2..]
                    .windows(2)
                    .position(|window| window == end)
                    .ok_or_else(|| invalid("unterminated SQL string or comment"))?;
                cursor += 3 + offset;
            }
            [b'-' | b'/', ..] if remaining.starts_with(b"--") || remaining.starts_with(b"//") => {
                let Some(offset) = remaining.iter().position(|byte| *byte == b'\n') else {
                    break;
                };
                cursor += offset;
            }
            _ => {}
        }
        cursor += 1;
    }
    Ok(count)
}

fn quoted_end(text: &[u8], quote: u8) -> Result<usize, io::Error> {
    let mut cursor = 1;
    while let Some(&byte) = text.get(cursor) {
        if quote == b'\'' && byte == b'\\' {
            cursor += 2;
        } else if byte == quote {
            if text.get(cursor + 1) != Some(&quote) {
                return Ok(cursor);
            }
            cursor += 2;
        } else {
            cursor += 1;
        }
    }
    Err(invalid("unterminated quoted SQL text"))
}

fn encode(parameter: &StatementParameter) -> Result<(&'static str, Option<String>), io::Error> {
    let (kind, text) = match parameter {
        StatementParameter::Null => return Ok(("TEXT", None)),
        StatementParameter::Text(text) if !text.contains('\0') => ("TEXT", text.clone()),
        StatementParameter::Text(_) => return Err(invalid("text bindings cannot contain NUL")),
        StatementParameter::Boolean(value) => ("BOOLEAN", value.to_string()),
        StatementParameter::Number(number) => {
            let text = number.to_string();
            if !text.contains(['.', 'e', 'E']) {
                ("FIXED", text)
            } else {
                ("REAL", float_text(&text)?)
            }
        }
        StatementParameter::Typed(TypedParameter::Decimal(text)) => {
            if serde_json::from_str::<Number>(text).is_err() || text.trim() != text {
                return Err(invalid("invalid exact decimal binding"));
            }
            ("TEXT", text.clone())
        }
        StatementParameter::Typed(TypedParameter::Binary(base64)) => {
            if base64.len() > MAX_PARAMETER_BYTES {
                return Err(invalid("binary binding exceeds the byte limit"));
            }
            let bytes = STANDARD
                .decode(base64)
                .map_err(|_| invalid("invalid binary binding"))?;
            let mut hex = String::with_capacity(bytes.len() * 2);
            const DIGITS: &[u8] = b"0123456789abcdef";
            for byte in bytes {
                hex.push(DIGITS[(byte >> 4) as usize] as char);
                hex.push(DIGITS[(byte & 15) as usize] as char);
            }
            ("BINARY", hex)
        }
        StatementParameter::Typed(TypedParameter::Json(value)) => ("TEXT", value.to_string()),
        StatementParameter::Typed(TypedParameter::Timestamp(value)) => {
            if !(1678..=2261).contains(&value.year()) {
                return Err(invalid("timestamp year must be between 1678 and 2261"));
            }
            let nanos = value
                .timestamp_nanos_opt()
                .ok_or_else(|| invalid("timestamp is outside the nanosecond range"))?;
            (
                "TIMESTAMP_TZ",
                format!("{nanos} {}", 1440 + value.offset().local_minus_utc() / 60),
            )
        }
    };
    Ok((kind, Some(text)))
}

fn float_text(text: &str) -> Result<String, io::Error> {
    let value = text
        .parse::<f64>()
        .ok()
        .filter(|value| value.is_finite())
        .ok_or_else(|| invalid("floating-point binding must be finite"))?;
    if value != 0.0 && (value.abs() >= 1e6 || value.abs() < 1e-4) {
        let scientific = format!("{value:e}");
        let (mantissa, exponent) = scientific.split_once('e').expect("scientific notation");
        let exponent = exponent.parse::<i32>().expect("bounded float exponent");
        return Ok(format!("{mantissa}e{exponent:+03}"));
    }
    Ok(value.to_string())
}

fn invalid(message: &'static str) -> io::Error {
    io::Error::new(io::ErrorKind::InvalidInput, message)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn preserves_typed_parameters_and_counts_only_unquoted_placeholders() {
        let wire = r#"[900719925474099312345,{"type":"decimal","value":"1.2300"},{"type":"binary","value":"AP8="},{"type":"timestamp","value":"1970-01-01T01:00:00.000000007+01:00"},{"type":"json","value":{"amount":1.000000000000000001}},null,true,1e7]"#;
        let parameters: Vec<StatementParameter> = serde_json::from_str(wire).unwrap();
        let restored = serde_json::from_slice::<Vec<StatementParameter>>(
            &serde_json::to_vec(&parameters).unwrap(),
        )
        .unwrap();
        let sql = "SELECT '?''?', \"??\", $$?$$, ?, ?, ?, ?, ?, ?, ?, ? /*?*/ -- ?\n // ?\n";
        let actual = encode_bindings(sql, &restored).unwrap();
        for (index, expected) in [
            ("FIXED", Some("900719925474099312345")),
            ("TEXT", Some("1.2300")),
            ("BINARY", Some("00ff")),
            ("TIMESTAMP_TZ", Some("7 1500")),
            ("TEXT", Some(r#"{"amount":1.000000000000000001}"#)),
            ("TEXT", None),
            ("BOOLEAN", Some("true")),
            ("REAL", Some("1e+07")),
        ]
        .into_iter()
        .enumerate()
        {
            assert_eq!(
                actual[&(index + 1).to_string()],
                json!({"type":expected.0,"value":expected.1})
            );
        }
        assert!(encode_bindings("SELECT /* unterminated", &[]).is_err());
        assert!(encode_bindings("SELECT ?", &[StatementParameter::Text("a\0b".into())]).is_err());
    }
}
