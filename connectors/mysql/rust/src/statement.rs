// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::failure::DatabaseFailure;
use dex_connectors_sdk::FailureKind;
use mysql_async::{Params, Value as MySqlValue};
use serde_json::Value;

const READ_KEYWORDS: &[&str] = &[
    "SELECT", "WITH", "TABLE", "VALUES", "SHOW", "EXPLAIN", "DESCRIBE", "DESC",
];

const WRITE_KEYWORDS: &[&str] = &["INSERT", "UPDATE", "DELETE", "REPLACE", "WITH"];

pub(crate) struct BoundStatement<'a> {
    pub(crate) sql: &'a str,
    pub(crate) values: Params,
    pub(crate) parameter_count: usize,
}

impl<'a> BoundStatement<'a> {
    pub(crate) fn query(sql: &'a str, parameters: &[Value]) -> Result<Self, DatabaseFailure> {
        Self::bind(sql, parameters, READ_KEYWORDS, None)
    }

    pub(crate) fn write(
        sql: &'a str,
        parameters: &[Value],
        key: Option<&str>,
    ) -> Result<Self, DatabaseFailure> {
        Self::bind(sql, parameters, WRITE_KEYWORDS, key)
    }

    fn bind(
        sql: &'a str,
        parameters: &[Value],
        keywords: &[&str],
        key: Option<&str>,
    ) -> Result<Self, DatabaseFailure> {
        if sql.len() > 1 << 20
            || sql.contains('\0')
            || !keywords.contains(&leading_keyword(sql).as_str())
        {
            return Err(validation(
                "MySQL requires one supported SQL statement of at most 1 MiB",
            ));
        }
        let count = parameters.len() + usize::from(key.is_some());
        if count > u16::MAX as usize {
            return Err(validation("MySQL supports at most 65535 bind values"));
        }
        let mut bytes = key.map_or(0, str::len);
        let mut values = Vec::with_capacity(count);
        for parameter in parameters {
            let value = match parameter {
                Value::Null => MySqlValue::NULL,
                Value::Bool(value) => MySqlValue::Int(i64::from(*value)),
                Value::Number(value) => match (value.as_i64(), value.as_u64()) {
                    (Some(value), _) => MySqlValue::Int(value),
                    (None, Some(value)) => MySqlValue::UInt(value),
                    _ => MySqlValue::Bytes(value.to_string().into_bytes()),
                },
                Value::String(text) => MySqlValue::Bytes(text.as_bytes().to_vec()),
                json => MySqlValue::Bytes(json.to_string().into_bytes()),
            };
            bytes += match &value {
                MySqlValue::NULL => 0,
                MySqlValue::Bytes(bytes) => bytes.len(),
                _ => 8,
            };
            if bytes > 16 << 20 {
                return Err(validation("MySQL bind values exceed 16 MiB"));
            }
            values.push(value);
        }
        if let Some(key) = key {
            values.push(MySqlValue::Bytes(key.as_bytes().to_vec()));
        }
        Ok(Self {
            sql,
            parameter_count: count,
            values: Params::Positional(values),
        })
    }
}

fn leading_keyword(mut sql: &str) -> String {
    loop {
        sql = sql.trim_start();
        if sql.starts_with("/*!") || sql.starts_with("/*M!") {
            return String::new();
        }
        if let Some(comment) = sql.strip_prefix("/*") {
            let Some((_, rest)) = comment.split_once("*/") else {
                return String::new();
            };
            sql = rest;
        } else if sql.starts_with('#') || is_dash_comment(sql) {
            let Some((_, rest)) = sql.split_once('\n') else {
                return String::new();
            };
            sql = rest;
        } else if let Some(rest) = sql.strip_prefix('(') {
            sql = rest;
        } else {
            let end = sql
                .find(|character: char| character != '_' && !character.is_alphabetic())
                .unwrap_or(sql.len());
            return sql[..end].to_ascii_uppercase();
        }
    }
}

fn is_dash_comment(sql: &str) -> bool {
    sql.strip_prefix("--").is_some_and(|rest| {
        rest.chars()
            .next()
            .is_none_or(|character| character.is_whitespace() || character.is_control())
    })
}

fn validation(message: &str) -> DatabaseFailure {
    DatabaseFailure::defect(FailureKind::Validation, message)
}
