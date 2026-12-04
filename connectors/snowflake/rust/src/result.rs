// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client,
    cancellation::{Status, valid_handle},
    generated_definitions::GetStatementResult,
    result_partition, result_values,
    submission::created_at,
};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, Rfc3339NanoTimestamp, ValidationError, providerhttp,
};
use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::{
    collections::{BTreeMap, HashSet},
    sync::Arc,
    time::SystemTime,
};

const OPERATION: &str = "getStatementResult";

/// Identify a statement and one zero-based result partition.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetStatementResultInput {
    /// Statement handle returned by submission.
    pub statement_handle: String,
    /// Partition 0 includes result metadata.
    pub partition: i64,
    /// Reuse partition-zero columns when reading later partitions.
    pub columns: Vec<Column>,
}

/// Metadata for one Snowflake result column.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct Column {
    /// Result column name or alias.
    pub name: String,
    /// SQL API column type such as fixed, real, or variant.
    #[serde(rename = "type")]
    pub column_type: String,
    /// Number of declared significant digits.
    #[serde(
        deserialize_with = "integer_or_default",
        skip_serializing_if = "is_zero"
    )]
    pub precision: i64,
    /// Number of fractional digits where applicable.
    #[serde(
        deserialize_with = "integer_or_default",
        skip_serializing_if = "is_zero"
    )]
    pub scale: i64,
    /// Declared size for text and binary columns.
    #[serde(
        deserialize_with = "integer_or_default",
        skip_serializing_if = "is_zero"
    )]
    pub length: i64,
    /// Whether the column permits SQL NULL.
    #[serde(deserialize_with = "bool_or_default")]
    pub nullable: bool,
}

/// Counts for a data modification statement.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct StatementStats {
    /// Rows inserted.
    pub rows_inserted: i64,
    /// Rows updated.
    pub rows_updated: i64,
    /// Rows deleted.
    pub rows_deleted: i64,
    /// Duplicate rows updated.
    pub duplicate_rows_updated: i64,
}

/// A completed result partition, or a status without result rows.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct StatementResult {
    /// Snowflake statement handle.
    pub statement_handle: String,
    /// Ordered result column metadata.
    pub columns: Vec<Column>,
    /// Decoded rows keyed by column name.
    pub rows: Vec<BTreeMap<String, Value>>,
    /// Zero-based result partition.
    pub partition: i64,
    /// Total partitions, reported only in partition zero.
    #[serde(default, skip_serializing_if = "is_zero")]
    pub partition_count: i64,
    /// Total rows across all partitions, when reported by Snowflake.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub total_row_count: Option<i64>,
    /// Whether more rows were available than fit the configured limits.
    #[serde(default, skip_serializing_if = "std::ops::Not::not")]
    pub truncated: bool,
    /// DML counts when returned by Snowflake.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub stats: Option<StatementStats>,
    /// Timestamp when Snowflake created the statement.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub submitted_at: Option<Rfc3339NanoTimestamp>,
}

/// Query bound to a Snowflake client and connection.
pub struct GetStatementResultOperation(pub(crate) Arc<Client>);

impl Query for GetStatementResultOperation {
    type Input = GetStatementResultInput;
    type Output = StatementResult;
    fn definition(&self) -> QueryDefinition {
        GetStatementResult::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if !valid_handle(&input.statement_handle)
            || input.partition < 0
            || (input.partition > 0 && (input.columns.is_empty() || !unique(&input.columns)))
        {
            return failed(
                "defect",
                StatementResult::default(),
                Receipt::default(),
                FailureKind::Validation,
                "invalid statement handle, partition, or later partition columns",
            );
        }
        let mut path = format!("/api/v2/statements/{}", input.statement_handle);
        if input.partition > 0 {
            path.push_str(&format!("?partition={}", input.partition));
        }
        let empty = StatementResult {
            statement_handle: input.statement_handle.clone(),
            partition: input.partition,
            ..StatementResult::default()
        };
        let response = match self.0.send(call, "GET", &path, None) {
            Ok(response) => response,
            Err(FailureKind::Authentication) => {
                return failed(
                    "defect",
                    empty,
                    Receipt::default(),
                    FailureKind::Authentication,
                    "Snowflake connection credentials are invalid",
                );
            }
            Err(FailureKind::Availability) => {
                return retry(
                    FailureKind::Availability,
                    "Snowflake credentials are temporarily unavailable",
                    0.0,
                );
            }
            Err(kind) => return retry(kind, "The Snowflake SQL API request failed", 0.0),
        };
        if response.status() == 200 {
            completed(&self.0, call, input, empty, response)
        } else {
            status_response(call, empty, response)
        }
    }
}

/// Build the query Step with a named Snowflake connection.
pub fn new_get_statement_result_step<I>(
    config: QueryStepConfig<I, GetStatementResultOperation>,
) -> Result<QueryStep<I, GetStatementResultOperation>, ValidationError> {
    if config.connection.provider != "snowflake" {
        return Err(ValidationError::new(
            "Snowflake connection provider differs",
        ));
    }
    QueryStep::new(config)
}

fn completed(
    client: &Client,
    call: &Call<'_>,
    input: &GetStatementResultInput,
    empty: StatementResult,
    mut response: providerhttp::ProviderHttpResponse,
) -> QueryAttempt<StatementResult> {
    let (max_rows, max_bytes) = (
        default_if_zero(client.config.max_rows, 1000),
        default_if_zero(client.config.max_response_bytes, 1 << 20),
    );
    let mut partition = match result_partition::read(&mut response, max_rows, max_bytes) {
        Ok(partition) => partition,
        Err(result_partition::ReadError::Transport) => {
            return retry(
                FailureKind::Transport,
                "The Snowflake SQL API response could not be read",
                0.0,
            );
        }
        Err(error) => {
            let kind = if matches!(error, result_partition::ReadError::TooLarge) {
                FailureKind::ResponseTooLarge
            } else {
                FailureKind::Protocol
            };
            return failed(
                "invalidResponse",
                empty,
                Status::default().receipt(call, &input.statement_handle),
                kind,
                "Snowflake returned an unreadable partition",
            );
        }
    };
    let receipt = partition.status.receipt(call, &input.statement_handle);
    let mut result = empty.clone();
    result.submitted_at = created_at(partition.status.created_on);
    if input.partition == 0 {
        let Some(metadata) = partition
            .metadata
            .take()
            .filter(|metadata| matches!(metadata.format.as_deref(), None | Some("" | "jsonv2")))
        else {
            return failed(
                "invalidResponse",
                empty,
                receipt,
                FailureKind::Protocol,
                "Snowflake returned partition zero without jsonv2 metadata",
            );
        };
        result.columns = metadata.columns.unwrap_or_default();
        if result
            .columns
            .iter()
            .any(|column| column.name.is_empty() || column.column_type.is_empty())
        {
            return failed(
                "invalidResponse",
                empty,
                receipt,
                FailureKind::Protocol,
                "Snowflake returned invalid column metadata",
            );
        }
        for column in &mut result.columns {
            column.column_type = column.column_type.to_lowercase();
        }
        result.partition_count = metadata
            .partition_info
            .map_or(0, |partitions| partitions.len() as i64);
        result.total_row_count = metadata.num_rows;
    } else {
        result.columns = input.columns.clone();
    }
    if !unique(&result.columns) {
        return failed(
            "defect",
            empty,
            receipt,
            FailureKind::Validation,
            "Use unique result column aliases",
        );
    }
    let Some((rows, truncated)) = decode_rows(&result.columns, partition.rows, max_bytes) else {
        return failed(
            "invalidResponse",
            empty,
            receipt,
            FailureKind::Protocol,
            "Snowflake returned invalid partition data",
        );
    };
    result.rows = rows;
    result.stats = partition.stats;
    result.truncated = truncated;
    if result.truncated {
        return failed(
            "truncated",
            result,
            receipt,
            FailureKind::ResponseTooLarge,
            "The partition exceeded the configured row or byte limit",
        );
    }
    QueryAttempt::branch("completed", result, receipt, None)
}

type ResultRow = BTreeMap<String, Value>;

fn decode_rows(
    columns: &[Column],
    raw: result_partition::Rows,
    max_bytes: usize,
) -> Option<(Vec<ResultRow>, bool)> {
    let mut rows = Vec::with_capacity(raw.rows.len());
    let mut bytes = 2;
    for row in raw.rows {
        if row.len() != columns.len() {
            return None;
        }
        let row: ResultRow = columns
            .iter()
            .zip(row)
            .map(|(column, value)| {
                Some((
                    column.name.clone(),
                    result_values::decode(column, value.as_deref())?,
                ))
            })
            .collect::<Option<_>>()?;
        let encoded = serde_json::to_string(&row).ok()?;
        bytes += encoded.len()
            + 1
            + encoded
                .chars()
                .map(|character| match character {
                    '<' | '>' | '&' => 5,
                    '\u{2028}' | '\u{2029}' => 3,
                    _ => 0,
                })
                .sum::<usize>();
        if bytes > max_bytes {
            return Some((rows, true));
        }
        rows.push(row);
    }
    Some((rows, raw.skipped))
}

fn status_response(
    call: &Call<'_>,
    mut empty: StatementResult,
    response: providerhttp::ProviderHttpResponse,
) -> QueryAttempt<StatementResult> {
    let http = response.status();
    let delay = providerhttp::parse_retry_after(
        response.headers().get("Retry-After").unwrap_or(""),
        SystemTime::now(),
    );
    let status = response
        .read_prefix(64 << 10)
        .ok()
        .and_then(|body| serde_json::from_slice::<Status>(&body).ok())
        .unwrap_or_default();
    let receipt = status.receipt(call, &empty.statement_handle);
    if http == 202 {
        empty.submitted_at = created_at(status.created_on);
        return QueryAttempt::branch("running", empty, receipt, None);
    }
    let message = status.message(http);
    match http {
        429 => retry(FailureKind::RateLimit, &message, delay),
        500 | 502 | 503 | 504 => retry(FailureKind::Availability, &message, delay),
        _ => failed(
            "providerRejected",
            empty,
            receipt,
            status.failure_kind(http),
            &message,
        ),
    }
}

fn unique(columns: &[Column]) -> bool {
    let mut names = HashSet::new();
    columns.iter().all(|column| names.insert(&column.name))
}
fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<StatementResult> {
    QueryAttempt::retry(Failure::new(kind, "snowflake", OPERATION, message), delay)
}
fn failed(
    branch: &str,
    value: StatementResult,
    receipt: Receipt,
    kind: FailureKind,
    message: &str,
) -> QueryAttempt<StatementResult> {
    QueryAttempt::branch(
        branch,
        value,
        receipt,
        Some(Failure::new(kind, "snowflake", OPERATION, message)),
    )
}
fn is_zero(value: &i64) -> bool {
    *value == 0
}
fn default_if_zero(value: usize, default: usize) -> usize {
    if value == 0 { default } else { value }
}
fn integer_or_default<'de, D: serde::Deserializer<'de>>(deserializer: D) -> Result<i64, D::Error> {
    Ok(Option::deserialize(deserializer)?.unwrap_or_default())
}
fn bool_or_default<'de, D: serde::Deserializer<'de>>(deserializer: D) -> Result<bool, D::Error> {
    Ok(Option::deserialize(deserializer)?.unwrap_or_default())
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::io::{Cursor, Write};

    #[test]
    fn reads_gzip_rows_with_an_exact_decimal_and_discards_unretained_rows() {
        let body=br#"{"resultSetMetaData":{"rowType":[{"name":"PAYLOAD","type":"variant"}],"numRows":2,"partitionInfo":[{}]},"data":[["{\"amount\":90071992547409939999,\"decimal\":1.000000000000000001}"],{"unretained":true}]}"#;
        let mut gzip = flate2::write::GzEncoder::new(Vec::new(), flate2::Compression::fast());
        gzip.write_all(body).unwrap();
        let headers =
            providerhttp::ResponseHeaders::new(vec![("Content-Encoding".into(), "gzip".into())]);
        let mut response = providerhttp::ProviderHttpResponse::new(
            200,
            headers,
            Box::new(Cursor::new(gzip.finish().unwrap())),
        );
        let partition = result_partition::read(&mut response, 1, 1024).ok().unwrap();
        let columns = partition.metadata.unwrap().columns.unwrap();
        let (rows, truncated) = decode_rows(&columns, partition.rows, 1024).unwrap();
        assert!(truncated);
        assert_eq!(
            rows[0]["PAYLOAD"]["amount"].to_string(),
            "90071992547409939999"
        );
        assert_eq!(
            rows[0]["PAYLOAD"]["decimal"].to_string(),
            "1.000000000000000001"
        );
    }

    #[test]
    fn encoded_byte_budget_includes_go_json_html_escapes() {
        let columns = vec![Column {
            name: "TEXT".into(),
            column_type: "text".into(),
            ..Column::default()
        }];
        let raw_rows = || result_partition::Rows {
            rows: vec![vec![Some("<".into())]],
            skipped: false,
        };
        let (rows, truncated) = decode_rows(&columns, raw_rows(), 18).unwrap();
        assert!(rows.is_empty());
        assert!(truncated);
        let (rows, truncated) = decode_rows(&columns, raw_rows(), 20).unwrap();
        assert_eq!(rows[0]["TEXT"], "<");
        assert!(!truncated);
    }
}
