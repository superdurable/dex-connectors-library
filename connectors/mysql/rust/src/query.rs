// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, Column, failure::DatabaseFailure, generated_definitions::QueryRows, session::Session,
    statement::BoundStatement,
};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, Rfc3339NanoTimestamp, ValidationError,
};
use serde::{Deserialize, Serialize};
use serde_json::{Map, Value};
use std::{sync::Arc, thread, time::Duration};

const OPERATION: &str = "query";

/// One read-only MySQL statement and its values.
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct QueryRowsInput {
    /// Application-authored SQL with positional parameters (for example, `SELECT ?`).
    pub statement: String,
    /// Values for positional ? placeholders. Strings preserve exact decimal or integer text.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub parameters: Vec<Value>,
}

/// Decoded rows and column metadata from one read-only transaction.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct RowSet {
    /// Columns in MySQL's statement order.
    pub columns: Vec<Column>,
    /// Included rows, keyed by alias or column name.
    pub rows: Vec<Map<String, Value>>,
    /// Whether the response exceeded a configured row or byte limit.
    #[serde(default, skip_serializing_if = "std::ops::Not::not")]
    pub truncated: bool,
}

/// Executes the MySQL read-only query operation.
pub struct QueryRowsOperation(Arc<Client>);

impl Client {
    /// Bind a query operation to this connection.
    pub fn query_rows(self: &Arc<Self>) -> QueryRowsOperation {
        QueryRowsOperation(Arc::clone(self))
    }
}

/// Build a Dex Query Step for a MySQL connection.
///
/// Returns a validation error if Step options, Flow routes, or the connection are invalid.
pub fn new_query_rows_step<Input>(
    config: QueryStepConfig<Input, QueryRowsOperation>,
) -> Result<QueryStep<Input, QueryRowsOperation>, ValidationError> {
    if config.connection.provider != "mysql" {
        return Err(ValidationError::new("MySQL connection provider differs"));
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
        let statement = match BoundStatement::query(&input.statement, &input.parameters) {
            Ok(statement) => statement,
            Err(error) => return failed_attempt(call, None, error),
        };
        let credentials = match self.0.password(call) {
            Ok(credentials) => credentials,
            Err(error) => return failed_attempt(call, None, error),
        };
        // A synchronous Step may be invoked on a Tokio thread.
        thread::scope(|scope| {
            let task = thread::Builder::new()
                .name("mysql-query".into())
                .spawn_scoped(scope, || {
                    let Ok(executor) = tokio::runtime::Builder::new_current_thread()
                        .enable_all()
                        .build()
                    else {
                        return worker_failure(call);
                    };
                    executor.block_on(self.read(call, credentials.password.reveal(), statement))
                });
            match task {
                Ok(task) => task
                    .join()
                    .unwrap_or_else(|panic| std::panic::resume_unwind(panic)),
                Err(_) => worker_failure(call),
            }
        })
    }
}

impl QueryRowsOperation {
    async fn read(
        &self,
        call: &Call<'_>,
        password: &str,
        statement: BoundStatement<'_>,
    ) -> QueryAttempt<RowSet> {
        let settings = &self.0.config;
        let bound = settings.connect_timeout + settings.statement_timeout + Duration::from_secs(5);
        let start = async {
            let mut session = match Session::connect(settings, password).await {
                Ok(session) => session,
                Err(error) => return failed_attempt(call, None, error),
            };
            match session.read(settings, statement).await {
                Ok(output) if output.truncated => QueryAttempt::branch(
                    "truncated",
                    output,
                    receipt(call, Some(&session)),
                    Some(Failure::new(
                        FailureKind::ResponseTooLarge,
                        "mysql",
                        OPERATION,
                        "The statement exceeded maxRows or maxResponseBytes",
                    )),
                ),
                Ok(output) => {
                    QueryAttempt::branch("completed", output, receipt(call, Some(&session)), None)
                }
                Err(error) => failed_attempt(call, Some(&session), error),
            }
        };
        tokio::time::timeout(bound, start)
            .await
            .unwrap_or_else(|_| {
                failed_attempt(
                    call,
                    None,
                    DatabaseFailure::retry(FailureKind::Transport, "MySQL call timed out"),
                )
            })
    }
}

fn worker_failure(call: &Call<'_>) -> QueryAttempt<RowSet> {
    failed_attempt(
        call,
        None,
        DatabaseFailure::retry(
            FailureKind::Availability,
            "MySQL query executor is unavailable",
        ),
    )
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
            if let Some(number) = error.error_number {
                receipt
                    .metadata
                    .insert("errorNumber".into(), number.to_string());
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

pub(crate) fn receipt(call: &Call<'_>, session: Option<&Session>) -> Receipt {
    Receipt {
        call_id: call.id.clone(),
        idempotency_key: call.idempotency_key.clone(),
        provider: "mysql".into(),
        observed_at: Rfc3339NanoTimestamp::now_utc(),
        metadata: session
            .into_iter()
            .flat_map(Session::receipt_metadata)
            .collect(),
        ..Receipt::default()
    }
}
