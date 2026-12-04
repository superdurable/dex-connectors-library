// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::failure::DatabaseFailure;
use dex_connectors_sdk::FailureKind;
use mssql_tds::{
    datatypes::{sql_string::SqlString, sqltypes::SqlType},
    message::parameters::rpc_parameters::{RpcParameter, StatusFlags},
};
use serde_json::Value;

pub(crate) struct BoundStatement {
    pub(crate) sql: String,
    pub(crate) parameters: Vec<RpcParameter>,
}

const DENIED: &[&str] = &[
    "BEGIN",
    "COMMIT",
    "ROLLBACK",
    "SAVE",
    "TRAN",
    "TRANSACTION",
    "DISTRIBUTED",
    "EXEC",
    "EXECUTE",
    "USE",
    "SETUSER",
    "REVERT",
    "IF",
    "WHILE",
    "GOTO",
    "RETURN",
    "BREAK",
    "CONTINUE",
    "WAITFOR",
    "DECLARE",
    "DEALLOCATE",
    "CREATE",
    "ALTER",
    "DROP",
    "TRUNCATE",
    "GRANT",
    "DENY",
    "REVOKE",
    "TRIGGER",
    "STATISTICS",
    "BACKUP",
    "RESTORE",
    "DBCC",
    "KILL",
    "SHUTDOWN",
    "RECONFIGURE",
    "CHECKPOINT",
    "LOAD",
    "DUMP",
    "BULK",
    "OPENROWSET",
    "OPENDATASOURCE",
    "OPENQUERY",
    "ROWCOUNT",
    "TEXTSIZE",
    "IDENTITY_INSERT",
    "PRINT",
    "RAISERROR",
    "READTEXT",
    "WRITETEXT",
    "UPDATETEXT",
];

impl BoundStatement {
    pub(crate) fn query(sql: &str, values: &[Value]) -> Result<Self, DatabaseFailure> {
        Self::bind(sql, values, None, &["SELECT", "WITH"])
    }

    pub(crate) fn write(
        sql: &str,
        values: &[Value],
        key: Option<&str>,
    ) -> Result<Self, DatabaseFailure> {
        if key == Some("") {
            return Err(invalid(
                "SQL Server idempotency placeholder needs a stable Call ID",
            ));
        }
        Self::bind(
            sql,
            values,
            key,
            &["INSERT", "UPDATE", "DELETE", "MERGE", "WITH"],
        )
    }

    fn bind(
        sql: &str,
        values: &[Value],
        key: Option<&str>,
        allowed: &[&str],
    ) -> Result<Self, DatabaseFailure> {
        if sql.len() > 1 << 20 || sql.contains('\0') {
            return Err(invalid(
                "SQL Server statement must have no NUL and fit in 1 MiB",
            ));
        }
        let parameter_count = values.len() + usize::from(key.is_some());
        if parameter_count > 2098 {
            return Err(invalid("SQL Server accepts at most 2098 bind values"));
        }
        validate_tokens(&tokens(sql)?, parameter_count, allowed)?;
        let mut bytes = 0;
        let mut parameters = Vec::with_capacity(parameter_count);
        let typed_values = values
            .iter()
            .map(encode_parameter)
            .chain(key.map(|key| encode_text(key.to_owned())));
        for (index, (value, size)) in typed_values.enumerate() {
            bytes += size;
            if bytes > 16 << 20 {
                return Err(invalid("SQL Server parameters exceed 16 MiB"));
            }
            parameters.push(RpcParameter::new(
                Some(format!("@p{}", index + 1)),
                StatusFlags::empty(),
                value,
            ));
        }
        Ok(Self {
            sql: sql.into(),
            parameters,
        })
    }
}

fn encode_parameter(value: &Value) -> (SqlType, usize) {
    match value {
        Value::Null => (SqlType::NVarchar(None, 1), 0),
        Value::Bool(value) => (SqlType::Bit(Some(*value)), 1),
        Value::Number(value) if value.as_i64().is_some() => (SqlType::BigInt(value.as_i64()), 8),
        Value::String(value) => encode_text(value.clone()),
        value => encode_text(value.to_string()),
    }
}

fn encode_text(value: String) -> (SqlType, usize) {
    let size = value.len();
    let units = value.encode_utf16().count();
    let text = Some(SqlString::from_utf8_string(value));
    if units <= 4000 {
        (SqlType::NVarchar(text, units.max(1) as u16), size)
    } else {
        (SqlType::NVarcharMax(text), size)
    }
}

fn validate_tokens(
    tokens: &[&str],
    parameter_count: usize,
    allowed: &[&str],
) -> Result<(), DatabaseFailure> {
    let mut tokens = tokens
        .iter()
        .copied()
        .skip_while(|token| *token == "(")
        .peekable();
    if !tokens.peek().is_some_and(|token| {
        allowed
            .iter()
            .any(|allowed| token.eq_ignore_ascii_case(allowed))
    }) {
        return Err(invalid(
            "SQL Server statement starts with an unsupported keyword",
        ));
    }
    let mut seen = vec![false; parameter_count];
    let mut ended = false;
    while let Some(token) = tokens.next() {
        if token == ";" {
            ended = true;
            continue;
        }
        if ended {
            return Err(invalid("SQL Server accepts one statement"));
        }
        if DENIED.iter().any(|word| token.eq_ignore_ascii_case(word)) {
            let hint = token.eq_ignore_ascii_case("USE")
                && tokens.peek().is_some_and(|next| {
                    next.eq_ignore_ascii_case("HINT") || next.eq_ignore_ascii_case("PLAN")
                });
            if !hint {
                return Err(invalid(
                    "SQL Server statement contains a disallowed keyword",
                ));
            }
        }
        if token.starts_with('@') && !token.starts_with("@@") {
            let position = token
                .strip_prefix("@p")
                .filter(|digits| {
                    !digits.starts_with('0') && digits.bytes().all(|byte| byte.is_ascii_digit())
                })
                .and_then(|digits| digits.parse::<usize>().ok())
                .and_then(|position| position.checked_sub(1))
                .and_then(|position| seen.get_mut(position))
                .ok_or_else(|| {
                    invalid(
                        "SQL Server references an unbound parameter; use lowercase @p1 through @pN",
                    )
                })?;
            *position = true;
        }
    }
    if seen.contains(&false) {
        return Err(invalid(
            "SQL Server bind value has no referenced placeholder",
        ));
    }
    Ok(())
}

fn tokens(mut remaining: &str) -> Result<Vec<&str>, DatabaseFailure> {
    let mut tokens = Vec::new();
    while let Some(character) = remaining.chars().next() {
        let width = character.len_utf8();
        if character.is_whitespace() {
            remaining = &remaining[width..];
        } else if remaining.starts_with("--") {
            remaining = remaining
                .find(['\n', '\r'])
                .map_or("", |end| &remaining[end..]);
        } else if remaining.starts_with("/*") {
            remaining = &remaining[comment_end(remaining)?..];
        } else if matches!(character, '\'' | '"' | '[') {
            tokens.push("<quoted>");
            let closing = if character == '[' {
                b']'
            } else {
                character as u8
            };
            remaining = &remaining[delimited_end(remaining, closing)?..];
        } else {
            let end = if is_identifier_character(character) {
                remaining
                    .find(|character| !is_identifier_character(character))
                    .unwrap_or(remaining.len())
            } else {
                width
            };
            tokens.push(&remaining[..end]);
            remaining = &remaining[end..];
        }
    }
    Ok(tokens)
}

fn is_identifier_character(character: char) -> bool {
    character.is_alphanumeric() || matches!(character, '_' | '#' | '$' | '@')
}

fn delimited_end(text: &str, closing: u8) -> Result<usize, DatabaseFailure> {
    let mut bytes = text.bytes().enumerate().skip(1).peekable();
    while let Some((index, byte)) = bytes.next() {
        if byte == closing {
            if bytes.peek().is_some_and(|(_, next)| *next == closing) {
                bytes.next();
            } else {
                return Ok(index + 1);
            }
        }
    }
    Err(invalid(
        "SQL Server statement has an unterminated literal or identifier",
    ))
}

fn comment_end(text: &str) -> Result<usize, DatabaseFailure> {
    let mut index = 2;
    let mut depth = 1;
    let bytes = text.as_bytes();
    while index + 1 < bytes.len() {
        match &bytes[index..index + 2] {
            b"/*" => {
                depth += 1;
                index += 2;
            }
            b"*/" => {
                depth -= 1;
                if depth == 0 {
                    return Ok(index + 2);
                }
                index += 2;
            }
            _ => index += 1,
        }
    }
    Err(invalid(
        "SQL Server statement has an unterminated block comment",
    ))
}

fn invalid(message: &str) -> DatabaseFailure {
    DatabaseFailure::defect(FailureKind::Validation, message)
}
