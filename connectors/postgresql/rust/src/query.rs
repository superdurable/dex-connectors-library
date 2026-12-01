// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, Column, failure::DatabaseFailure, generated_definitions::QueryRows, session::Session,
    statement::BoundStatement, values::BoundedRows,
};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, Rfc3339NanoTimestamp, ValidationError,
};
use serde::{Deserialize, Serialize};
use serde_json::{Map, Value};
use std::sync::Arc;

const OPERATION: &str = "query";

/// One read-only PostgreSQL statement and its values.
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct QueryRowsInput {
    /// Application-authored SQL with positional parameters (for example, `SELECT $1::text`).
    pub statement: String,
    /// Values for $1 through $n. Strings preserve exact decimal or integer text.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub parameters: Vec<Value>,
}

/// Decoded rows and column metadata from one read-only transaction.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct RowSet {
    /// Columns in PostgreSQL's statement order.
    pub columns: Vec<Column>,
    /// Included rows, keyed by alias or column name.
    pub rows: Vec<Map<String, Value>>,
    /// Whether the response exceeded a configured row or byte limit.
    #[serde(default, skip_serializing_if = "std::ops::Not::not")]
    pub truncated: bool,
}

/// Executes the PostgreSQL read-only query operation.
pub struct QueryRowsOperation(Arc<Client>);

impl Client {
    /// Bind a query operation to this connection.
    pub fn query_rows(self: &Arc<Self>) -> QueryRowsOperation {
        QueryRowsOperation(Arc::clone(self))
    }
}

/// Build a Dex Query Step for a PostgreSQL connection.
///
/// Returns a validation error if Step options, Flow routes, or the connection are invalid.
pub fn new_query_rows_step<Input>(
    config: QueryStepConfig<Input, QueryRowsOperation>,
) -> Result<QueryStep<Input, QueryRowsOperation>, ValidationError> {
    if config.connection.provider != "postgresql" {
        return Err(ValidationError::new(
            "PostgreSQL connection provider differs",
        ));
    }
    QueryStep::new(config)
}

impl Query for QueryRowsOperation {
    type Input = QueryRowsInput;
    type Output = RowSet;

    fn definition(&self) -> QueryDefinition {
        QueryRows::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &QueryRowsInput) -> QueryAttempt<RowSet> {
        let start = || {
            let statement = BoundStatement::new(&input.statement, &input.parameters)?;
            let credentials = self.0.password(call)?;
            let session = Session::connect(&self.0.config, credentials.password.reveal())?;
            Ok((statement, session))
        };
        let (statement, session) = match start() {
            Ok(value) => value,
            Err(error) => return failed_attempt(call, None, error),
        };
        match self.read(&session, &statement) {
            Ok(output) if output.truncated => QueryAttempt::branch(
                "truncated",
                output,
                receipt(call, Some(&session)),
                Some(Failure::new(
                    FailureKind::ResponseTooLarge,
                    "postgresql",
                    OPERATION,
                    "The statement exceeded maxRows or maxResponseBytes",
                )),
            ),
            Ok(output) => {
                QueryAttempt::branch("completed", output, receipt(call, Some(&session)), None)
            }
            Err(error) => failed_attempt(call, Some(&session), error),
        }
    }
}

impl QueryRowsOperation {
    fn read(
        &self,
        session: &Session,
        statement: &BoundStatement,
    ) -> Result<RowSet, DatabaseFailure> {
        let config = &self.0.config;
        session.begin(config.statement_timeout, true)?;
        let columns = statement.describe(&session.prepare(statement)?)?;
        let rows = BoundedRows::read(
            session.execute(statement)?,
            &columns,
            config.max_rows,
            config.max_response_bytes,
        )?;
        Ok(RowSet {
            columns,
            rows: rows.rows,
            truncated: rows.truncated,
        })
    }
}

fn failed_attempt(
    call: &Call<'_>,
    session: Option<&Session>,
    error: DatabaseFailure,
) -> QueryAttempt<RowSet> {
    match error.branch {
        None => QueryAttempt::retry(error.into_sdk(OPERATION), 0.0),
        Some(branch) => {
            let mut receipt = receipt(call, session);
            if let Some(state) = &error.sql_state {
                receipt.metadata.insert("sqlState".into(), state.clone());
            }
            QueryAttempt::branch(
                branch,
                RowSet::default(),
                receipt,
                Some(error.into_sdk(OPERATION)),
            )
        }
    }
}

fn receipt(call: &Call<'_>, session: Option<&Session>) -> Receipt {
    Receipt {
        call_id: call.id.clone(),
        idempotency_key: call.idempotency_key.clone(),
        provider: "postgresql".into(),
        observed_at: Rfc3339NanoTimestamp::now_utc(),
        metadata: session
            .into_iter()
            .flat_map(Session::receipt_metadata)
            .collect(),
        ..Receipt::default()
    }
}
