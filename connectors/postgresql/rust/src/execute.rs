// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, Column,
    failure::DatabaseFailure,
    generated_definitions::{ExecuteStatement, ExecuteStatementNonIdempotent},
    query::receipt,
    session::{CommitFailure, Session},
    statement::BoundStatement,
};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, ValidationError,
    singledispatch::{DecisionKind, Fence},
};
use serde::{Deserialize, Serialize};
use serde_json::{Map, Value};
use std::sync::Arc;

const EXECUTE: &str = "execute";
const NON_IDEMPOTENT: &str = "executeNonIdempotent";

/// One transactional PostgreSQL statement and its bind values.
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct ExecuteStatementInput {
    /// Application-authored SQL with positional parameters and optional RETURNING rows.
    pub statement: String,
    /// Values for $1 through $n. Strings preserve exact numeric text.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub parameters: Vec<Value>,
    /// Set to n + 1 to bind the stable call key in the final placeholder. Zero omits it.
    #[serde(default, skip_serializing_if = "is_zero")]
    pub idempotency_key_placeholder: usize,
    /// Roll back when the statement affects more rows. An absent limit does not constrain writes.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub max_rows_affected: Option<i64>,
}

/// The committed command, its affected row count, and bounded RETURNING rows.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct StatementExecution {
    /// Command name such as INSERT or UPDATE. Empty on failure.
    pub command: String,
    /// Number of rows reported by PostgreSQL's command tag.
    pub rows_affected: i64,
    /// RETURNING columns in PostgreSQL's statement order.
    pub columns: Vec<Column>,
    /// RETURNING rows, keyed by alias or column name.
    pub rows: Vec<Map<String, Value>>,
}

/// Executes a transactional statement that the caller has made safe to repeat.
pub struct ExecuteStatementOperation(Arc<Client>);

/// Executes a transactional statement using a Dex heartbeat fence around COMMIT.
pub struct ExecuteStatementNonIdempotentOperation(Arc<Client>);

impl Client {
    /// Bind a repeat-safe transactional write to this connection.
    pub fn execute_statement(self: &Arc<Self>) -> ExecuteStatementOperation {
        ExecuteStatementOperation(Arc::clone(self))
    }

    /// Bind a transactional write that must not run again after an unknown commit.
    pub fn execute_statement_non_idempotent(
        self: &Arc<Self>,
    ) -> ExecuteStatementNonIdempotentOperation {
        ExecuteStatementNonIdempotentOperation(Arc::clone(self))
    }
}

/// Build a repeat-safe Dex Mutation Step. Returns an error for an invalid connection or Step.
pub fn new_execute_statement_step<Input>(
    config: MutationStepConfig<Input, ExecuteStatementOperation>,
) -> Result<MutationStep<Input, ExecuteStatementOperation>, ValidationError> {
    check_provider(&config.connection.provider)?;
    MutationStep::new(config)
}

/// Build a fenced Dex Mutation Step. Returns an error for an invalid connection or Step.
pub fn new_execute_statement_non_idempotent_step<Input>(
    config: MutationStepConfig<Input, ExecuteStatementNonIdempotentOperation>,
) -> Result<MutationStep<Input, ExecuteStatementNonIdempotentOperation>, ValidationError> {
    check_provider(&config.connection.provider)?;
    MutationStep::new(config)
}

impl Mutation for ExecuteStatementOperation {
    type Input = ExecuteStatementInput;
    type Output = StatementExecution;

    fn definition(&self) -> MutationDefinition {
        ExecuteStatement::definition()
    }

    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> WriteAttempt {
        let (statement, mut session) = match bind_write(call, input).and_then(|statement| {
            self.0
                .open_session(call)
                .map(|session| (statement, session))
        }) {
            Ok(value) => value,
            Err(error) => return write_failure(EXECUTE, call, None, error),
        };
        match run_write(&self.0, &session, &statement, input.max_rows_affected) {
            Ok(output) => match session.commit(None) {
                Ok(()) => completed(call, &session, output),
                Err(CommitFailure::RolledBack(error) | CommitFailure::Unknown(error)) => {
                    write_failure(EXECUTE, call, Some(&session), error)
                }
            },
            Err(error) => write_failure(EXECUTE, call, Some(&session), error),
        }
    }
}

impl Mutation for ExecuteStatementNonIdempotentOperation {
    type Input = ExecuteStatementInput;
    type Output = StatementExecution;

    fn definition(&self) -> MutationDefinition {
        ExecuteStatementNonIdempotent::definition()
    }

    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> WriteAttempt {
        let statement = match bind_write(call, input) {
            Ok(statement) => statement,
            Err(error) => return write_failure(NON_IDEMPOTENT, call, None, error),
        };
        let Ok(fence) = Fence::with_write_window_fraction(
            call,
            self.definition().step_defaults.execute_method_timeout,
            call.max_sends(),
            5.0 / 6.0,
        ) else {
            return write_failure(
                NON_IDEMPOTENT,
                call,
                None,
                DatabaseFailure::defect(
                    FailureKind::LocalDefect,
                    "PostgreSQL dispatch fence could not start",
                ),
            );
        };
        let decision = fence.decide();
        match decision.kind {
            DecisionKind::SendAllowed => {}
            DecisionKind::FailClosed => {
                return checkpoint_retry("The PostgreSQL dispatch checkpoint could not be read");
            }
            _ => {
                return uncertain(call, None, earlier_commit());
            }
        }
        let has_prior_send = decision.prior_send_upper_bound > 0;
        let mut session = match self.0.open_session(call) {
            Ok(session) => session,
            Err(error) => return before_commit(call, &fence, has_prior_send, None, error),
        };
        let output = match run_write(&self.0, &session, &statement, input.max_rows_affected) {
            Ok(output) => output,
            Err(error) => {
                return before_commit(call, &fence, has_prior_send, Some(&session), error);
            }
        };
        match fence.dispatch(|deadline| session.commit(Some(deadline))) {
            Ok(Ok(())) => completed(call, &session, output),
            Ok(Err(CommitFailure::Unknown(error))) => uncertain(call, Some(&session), error),
            Ok(Err(CommitFailure::RolledBack(error))) => {
                // A lost checkpoint may make the next attempt uncertain; the send cap still holds.
                let _ = fence.record_can_resend();
                if has_prior_send && error.branch.is_some() {
                    return uncertain(call, Some(&session), earlier_commit());
                }
                write_failure(NON_IDEMPOTENT, call, Some(&session), error)
            }
            Err(_) => checkpoint_retry(
                "PostgreSQL rolled back before COMMIT because the dispatch checkpoint failed or its write window ended",
            ),
        }
    }
}

type WriteAttempt = MutationAttempt<StatementExecution>;

fn bind_write(
    call: &Call<'_>,
    input: &ExecuteStatementInput,
) -> Result<BoundStatement, DatabaseFailure> {
    let mut statement = BoundStatement::new(&input.statement, &input.parameters)?;
    if input.max_rows_affected.is_some_and(|limit| limit < 0) {
        return Err(DatabaseFailure::defect(
            FailureKind::Validation,
            "maxRowsAffected cannot be negative",
        ));
    }
    let final_placeholder = input.parameters.len() + 1;
    match input.idempotency_key_placeholder {
        0 => {}
        index if index == final_placeholder => {
            statement.append_idempotency_key(call.idempotency_key.as_str())?;
        }
        _ => {
            return Err(DatabaseFailure::defect(
                FailureKind::Validation,
                format!("idempotencyKeyPlaceholder must be zero or {final_placeholder}"),
            ));
        }
    }
    Ok(statement)
}

fn run_write(
    client: &Client,
    session: &Session,
    statement: &BoundStatement,
    max_rows_affected: Option<i64>,
) -> Result<StatementExecution, DatabaseFailure> {
    let (columns, rows) = session.run_statement(&client.config, statement, false)?;
    let command = rows.command.ok_or_else(|| {
        DatabaseFailure::limit(
            FailureKind::ResponseTooLarge,
            "PostgreSQL rolled back because RETURNING rows exceeded maxRows or maxResponseBytes",
        )
    })?;
    if max_rows_affected.is_some_and(|limit| command.rows_affected > limit) {
        return Err(DatabaseFailure::limit(
            FailureKind::Conflict,
            "PostgreSQL rolled back because the statement exceeded maxRowsAffected",
        ));
    }
    Ok(StatementExecution {
        command: command.name,
        rows_affected: command.rows_affected,
        columns,
        rows: rows.rows,
    })
}

fn before_commit(
    call: &Call<'_>,
    fence: &Fence<'_>,
    has_prior_send: bool,
    session: Option<&Session>,
    error: DatabaseFailure,
) -> WriteAttempt {
    if has_prior_send {
        if error.branch.is_some() {
            return uncertain(call, session, earlier_commit());
        }
    } else {
        // A lost checkpoint may make the next attempt uncertain; no write was committed here.
        let _ = fence.record_not_sent();
    }
    write_failure(NON_IDEMPOTENT, call, session, error)
}

fn write_failure(
    operation: &'static str,
    call: &Call<'_>,
    session: Option<&Session>,
    error: DatabaseFailure,
) -> WriteAttempt {
    match error.branch {
        Some(branch) => {
            let mut receipt = receipt(call, session);
            if let Some(state) = &error.sql_state {
                receipt.metadata.insert("sqlState".into(), state.clone());
            }
            MutationAttempt::branch(
                branch,
                StatementExecution::default(),
                receipt,
                Some(error.into_sdk(operation)),
            )
        }
        None => MutationAttempt::retry(error.into_sdk(operation), 0.0),
    }
}

fn completed(call: &Call<'_>, session: &Session, output: StatementExecution) -> WriteAttempt {
    MutationAttempt::branch("completed", output, receipt(call, Some(session)), None)
}

fn uncertain(call: &Call<'_>, session: Option<&Session>, error: DatabaseFailure) -> WriteAttempt {
    let mut receipt = receipt(call, session);
    if let Some(state) = &error.sql_state {
        receipt.metadata.insert("sqlState".into(), state.clone());
    }
    MutationAttempt::uncertain(
        StatementExecution::default(),
        error.into_sdk(NON_IDEMPOTENT),
        receipt,
    )
}

fn earlier_commit() -> DatabaseFailure {
    DatabaseFailure::retry(
        FailureKind::Transport,
        "An earlier PostgreSQL attempt may have committed the statement",
    )
}

fn checkpoint_retry(message: &'static str) -> WriteAttempt {
    MutationAttempt::retry(
        Failure::new(
            FailureKind::Availability,
            "postgresql",
            NON_IDEMPOTENT,
            message,
        ),
        0.0,
    )
}

fn check_provider(provider: &str) -> Result<(), ValidationError> {
    if provider != "postgresql" {
        return Err(ValidationError::new(
            "PostgreSQL connection provider differs",
        ));
    }
    Ok(())
}

fn is_zero(value: &usize) -> bool {
    *value == 0
}
