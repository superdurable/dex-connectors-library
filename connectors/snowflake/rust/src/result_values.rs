// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::Column;
use base64::{Engine, engine::general_purpose::STANDARD};
use chrono::{DateTime, Datelike, NaiveDateTime, Timelike, Utc};
use serde_json::{Value, json};
use std::sync::LazyLock;

static DECIMAL: LazyLock<regex::Regex> =
    LazyLock::new(|| regex::Regex::new(r"^-?[0-9]+(?:\.[0-9]+)?$").unwrap());
static DECFLOAT: LazyLock<regex::Regex> =
    LazyLock::new(|| regex::Regex::new(r"^-?[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?$").unwrap());
static EPOCH: LazyLock<regex::Regex> =
    LazyLock::new(|| regex::Regex::new(r"^(-?)([0-9]{1,12})(?:\.([0-9]{1,9}))?$").unwrap());
static DAYS: LazyLock<regex::Regex> =
    LazyLock::new(|| regex::Regex::new(r"^-?[0-9]{1,9}$").unwrap());

pub(crate) fn decode(column: &Column, text: Option<&str>) -> Option<Value> {
    let Some(text) = text else {
        return Some(Value::Null);
    };
    let value = match column.column_type.as_str() {
        "fixed" => {
            if !DECIMAL.is_match(text) {
                return None;
            }
            if column.scale == 0 && (1..=15).contains(&column.precision) {
                return text.parse::<i64>().ok().map(|number| json!(number));
            }
            text.to_owned()
        }
        "real" => return real(text),
        "decfloat" => {
            if !DECFLOAT.is_match(text) {
                return None;
            }
            text.to_owned()
        }
        "boolean" => {
            return match text {
                "1" | "t" | "T" | "true" | "TRUE" | "True" => Some(Value::Bool(true)),
                "0" | "f" | "F" | "false" | "FALSE" | "False" => Some(Value::Bool(false)),
                _ => None,
            };
        }
        "binary" => return binary(text).map(Value::String),
        "date" => {
            if !DAYS.is_match(text) {
                return None;
            }
            let seconds = text.parse::<i64>().ok()? * 86400;
            match DateTime::from_timestamp(seconds, 0) {
                Some(date) if (1..=9999).contains(&date.year()) => {
                    date.format("%Y-%m-%d").to_string()
                }
                _ => text.to_owned(),
            }
        }
        "time" => time_of_day(epoch(text)?.naive_utc()),
        "timestamp_ntz" | "timestamp_ltz" => {
            let time = epoch(text)?.naive_utc();
            if (1..=9999).contains(&time.year()) {
                timestamp(
                    time,
                    if column.column_type == "timestamp_ltz" {
                        "Z"
                    } else {
                        ""
                    },
                )
            } else {
                text.to_owned()
            }
        }
        "timestamp_tz" => zoned(text)?,
        "variant" | "object" | "array" | "map" => return serde_json::from_str(text).ok(),
        _ => text.to_owned(),
    };
    Some(Value::String(value))
}

fn real(text: &str) -> Option<Value> {
    match text.to_ascii_lowercase().as_str() {
        "nan" => return Some(json!("NaN")),
        "inf" | "infinity" => return Some(json!("Infinity")),
        "-inf" | "-infinity" => return Some(json!("-Infinity")),
        _ => {}
    }
    // Snowflake uses decimal notation for REAL values.
    let value = text.parse::<f64>().ok()?;
    value.is_finite().then(|| json!(value))
}

fn binary(text: &str) -> Option<String> {
    if !text.len().is_multiple_of(2) {
        return None;
    }
    let bytes: Option<Vec<_>> = text
        .as_bytes()
        .chunks_exact(2)
        .map(|pair| {
            let high = (pair[0] as char).to_digit(16)?;
            let low = (pair[1] as char).to_digit(16)?;
            Some((high * 16 + low) as u8)
        })
        .collect();
    Some(STANDARD.encode(bytes?))
}

fn epoch(text: &str) -> Option<DateTime<Utc>> {
    let parts = EPOCH.captures(text)?;
    let mut seconds = parts[2].parse::<i64>().ok()?;
    let mut nanos = parts.get(3).map_or(0, |digits| {
        let digits = digits.as_str();
        digits.parse::<u32>().expect("epoch fraction digits") * 10_u32.pow(9 - digits.len() as u32)
    });
    if &parts[1] == "-" {
        seconds = -seconds;
        if nanos != 0 {
            seconds -= 1;
            nanos = 1_000_000_000 - nanos;
        }
    }
    DateTime::from_timestamp(seconds, nanos)
}

fn zoned(text: &str) -> Option<String> {
    let (seconds, offset) = text.split_once(' ')?;
    if offset.is_empty() || offset.len() > 4 || !offset.bytes().all(|byte| byte.is_ascii_digit()) {
        return None;
    }
    let minutes = offset.parse::<i64>().ok()? - 1440;
    if minutes.abs() > 1440 {
        return None;
    }
    let time = epoch(seconds)?
        .naive_utc()
        .checked_add_signed(chrono::TimeDelta::minutes(minutes))?;
    if !(1..=9999).contains(&time.year()) {
        return Some(text.to_owned());
    }
    let offset = if minutes == 0 {
        "Z".into()
    } else {
        format!(
            "{}{:02}:{:02}",
            if minutes < 0 { '-' } else { '+' },
            minutes.abs() / 60,
            minutes.abs() % 60
        )
    };
    Some(timestamp(time, &offset))
}

fn timestamp(time: NaiveDateTime, offset: &str) -> String {
    format!("{}T{}{offset}", time.format("%Y-%m-%d"), time_of_day(time))
}

fn time_of_day(time: NaiveDateTime) -> String {
    let mut display = time.format("%H:%M:%S").to_string();
    if time.nanosecond() != 0 {
        let fractional = format!(".{:09}", time.nanosecond());
        display.push_str(fractional.trim_end_matches('0'));
    }
    display
}
