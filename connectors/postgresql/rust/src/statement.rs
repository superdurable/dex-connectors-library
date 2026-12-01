// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{failure::DatabaseFailure, session::ResultSet, values::Column};
use dex_connectors_sdk::FailureKind;
use serde_json::Value;
use std::{collections::HashSet, ffi::CString};

const MAXIMUM_STATEMENT_BYTES: usize = 1 << 20;
const MAXIMUM_PARAMETERS: usize = u16::MAX as usize;
const MAXIMUM_PARAMETER_BYTES: usize = 16 << 20;

pub(crate) struct BoundStatement {
    pub(crate) sql: CString,
    pub(crate) parameters: Vec<Option<CString>>,
}

impl BoundStatement {
    pub(crate) fn new(statement: &str, parameters: &[Value]) -> Result<Self, DatabaseFailure> {
        if statement.trim().is_empty() || statement.len() > MAXIMUM_STATEMENT_BYTES {
            return Err(defect(
                "PostgreSQL statement must be nonblank and at most 1 MiB",
            ));
        }
        let keyword = leading_keyword(statement);
        if matches!(
            keyword.to_ascii_uppercase().as_str(),
            "ABORT"
                | "BEGIN"
                | "COMMIT"
                | "END"
                | "PREPARE"
                | "RELEASE"
                | "ROLLBACK"
                | "SAVEPOINT"
                | "START"
                | "COPY"
        ) {
            return Err(defect(
                "Transaction control, prepared statements, and COPY are owned by the PostgreSQL connector",
            ));
        }
        let sql =
            CString::new(statement).map_err(|_| defect("PostgreSQL statement contains NUL"))?;
        if parameters.len() > MAXIMUM_PARAMETERS {
            return Err(defect(
                "PostgreSQL statement cannot bind more than 65535 parameters",
            ));
        }
        let mut bytes = 0;
        let parameters = parameters
            .iter()
            .map(|value| {
                let text = match value {
                    Value::Null => return Ok(None),
                    Value::String(text) => std::borrow::Cow::Borrowed(text.as_str()),
                    _ => std::borrow::Cow::Owned(value.to_string()),
                };
                bytes += text.len();
                if bytes > MAXIMUM_PARAMETER_BYTES {
                    return Err(defect("PostgreSQL parameters exceed 16 MiB combined"));
                }
                CString::new(text.as_bytes())
                    .map(Some)
                    .map_err(|_| defect("PostgreSQL text parameter contains NUL"))
            })
            .collect::<Result<_, _>>()?;
        Ok(Self { sql, parameters })
    }

    pub(crate) fn append_idempotency_key(&mut self, key: &str) -> Result<(), DatabaseFailure> {
        if self.parameters.len() == MAXIMUM_PARAMETERS {
            return Err(defect(
                "PostgreSQL statement cannot bind more than 65535 parameters",
            ));
        }
        self.parameters.push(Some(
            CString::new(key).map_err(|_| defect("PostgreSQL idempotency key contains NUL"))?,
        ));
        Ok(())
    }

    pub(crate) fn describe(&self, description: &ResultSet) -> Result<Vec<Column>, DatabaseFailure> {
        let parameter_count = description.parameter_count();
        if parameter_count != self.parameters.len() {
            return Err(defect(format!(
                "PostgreSQL statement uses {parameter_count} placeholders but {} parameters were bound",
                self.parameters.len()
            )));
        }
        let mut column_names = HashSet::new();
        (0..description.column_count())
            .map(|index| {
                let (name, type_oid) = description
                    .column(index)
                    .ok_or_else(DatabaseFailure::invalid_response)?;
                if !column_names.insert(name) {
                    return Err(defect(
                        "PostgreSQL statement returns duplicate column names; use unique aliases",
                    ));
                }
                Ok(Column::new(name, type_oid))
            })
            .collect()
    }
}

fn leading_keyword(mut statement: &str) -> &str {
    loop {
        statement = statement
            .trim_start_matches(|character: char| character.is_whitespace() || character == ';');
        if let Some(comment) = statement.strip_prefix("--") {
            statement = comment
                .split_once(['\n', '\r'])
                .map_or("", |(_, rest)| rest);
        } else if statement.starts_with("/*") {
            statement = skip_block_comment(statement);
        } else {
            let end =
                statement.find(|character: char| !character.is_alphabetic() && character != '_');
            return &statement[..end.unwrap_or(statement.len())];
        }
    }
}

fn skip_block_comment(comment: &str) -> &str {
    let bytes = comment.as_bytes();
    let mut index = 0;
    let mut depth = 0;
    while index + 1 < bytes.len() {
        match &bytes[index..index + 2] {
            b"/*" => {
                depth += 1;
                index += 2;
            }
            b"*/" => {
                depth -= 1;
                index += 2;
                if depth == 0 {
                    return &comment[index..];
                }
            }
            _ => index += 1,
        }
    }
    ""
}

fn defect(message: impl Into<String>) -> DatabaseFailure {
    DatabaseFailure::defect(FailureKind::Validation, message)
}
