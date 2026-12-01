// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, Column,
    failure::DatabaseFailure,
    generated_definitions::{ExecuteStatement, ExecuteStatementNonIdempotent},
    query::receipt,
    session::{CommitFailure, Session, call_budget, on_database_thread},
    statement::BoundStatement,
};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, ValidationError,
    singledispatch::{DecisionKind, Fence},
};
use serde::{Deserialize, Serialize};
use serde_json::{Map, Value};
use std::{sync::Arc, time::Instant};

const EXECUTE: &str = "execute";
const NON_IDEMPOTENT: &str = "executeNonIdempotent";

/// One transactional MySQL statement and its bind values.
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct ExecuteStatementInput {
    /// Application-authored SQL with positional parameters and optional RETURNING rows.
    pub statement: String,
    /// Values for positional ? placeholders. Strings preserve exact numeric text.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub parameters: Vec<Value>,
    /// Set to n + 1 to bind the stable call key in the final placeholder. Zero omits it.
    #[serde(default, skip_serializing_if = "is_zero")]
    pub idempotency_key_placeholder: usize,
    /// Roll back when the statement affects more rows. An absent limit does not constrain writes.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub max_rows_affected: Option<i64>,
}

/// The committed write outcome and any bounded MariaDB RETURNING rows.
#[derive(Clone, Debug, Deserialize, PartialEq, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct StatementExecution {
    /// Number of affected rows reported by the provider.
    pub rows_affected: i64,
    /// Unsigned decimal LAST_INSERT_ID() observed on the write session.
    pub last_insert_id: String,
    /// Warning and note count observed after the write.
    pub warning_count: i64,
    /// RETURNING columns in MySQL's statement order.
    pub columns: Vec<Column>,
    /// RETURNING rows, keyed by alias or column name.
    pub rows: Vec<Map<String, Value>>,
}

impl Default for StatementExecution {
    fn default() -> Self {
        Self {
            rows_affected: 0,
            last_insert_id: "0".into(),
            warning_count: 0,
            columns: Vec::new(),
            rows: Vec::new(),
        }
    }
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
        match bind_write(call, input) {
            Ok(statement) => run_bound_write(&self.0, call, input, statement, EXECUTE, None),
            Err(error) => write_failure(EXECUTE, call, None, error),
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
                    "MySQL dispatch fence could not start",
                ),
            );
        };
        let decision = fence.decide();
        match decision.kind {
            DecisionKind::SendAllowed => {}
            DecisionKind::FailClosed => {
                return checkpoint_retry("The MySQL dispatch checkpoint could not be read");
            }
            _ => {
                return uncertain(call, None, earlier_commit());
            }
        }
        run_bound_write(
            &self.0,
            call,
            input,
            statement,
            NON_IDEMPOTENT,
            Some(FencedCommit {
                fence: &fence,
                has_prior_send: decision.prior_send_upper_bound > 0,
            }),
        )
    }
}

type WriteAttempt = MutationAttempt<StatementExecution>;

#[derive(Clone, Copy)]
struct FencedCommit<'a> {
    fence: &'a Fence<'a>,
    has_prior_send: bool,
}

fn bind_write<'a>(
    call: &Call<'_>,
    input: &'a ExecuteStatementInput,
) -> Result<BoundStatement<'a>, DatabaseFailure> {
    if input.max_rows_affected.is_some_and(|limit| limit < 0) {
        return Err(DatabaseFailure::defect(
            FailureKind::Validation,
            "maxRowsAffected cannot be negative",
        ));
    }
    let final_placeholder = input.parameters.len() + 1;
    let key = match input.idempotency_key_placeholder {
        0 => None,
        index if index == final_placeholder => Some(call.idempotency_key.as_str()),
        _ => {
            return Err(DatabaseFailure::defect(
                FailureKind::Validation,
                "idempotencyKeyPlaceholder must be zero or one more than the number of parameters",
            ));
        }
    };
    BoundStatement::write(&input.statement, &input.parameters, key)
}

fn run_bound_write(
    client: &Client,
    call: &Call<'_>,
    input: &ExecuteStatementInput,
    statement: BoundStatement<'_>,
    operation: &'static str,
    fenced: Option<FencedCommit<'_>>,
) -> WriteAttempt {
    let credentials = match client.password(call) {
        Ok(credentials) => credentials,
        Err(error) => return before_commit(operation, call, fenced, None, error),
    };
    on_database_thread(|executor| {
        let config = &client.config;
        let call_deadline = Instant::now() + call_budget(config);
        let mut session = match executor.block_on(async {
            tokio::time::timeout_at(call_deadline.into(), Session::connect(config, credentials.password.reveal()))
                .await.map_err(|_| before_send_timeout())?
        }) {
            Ok(session) => session,
            Err(error) => return before_commit(operation, call, fenced, None, error),
        };
        let output = match executor.block_on(async {
            tokio::time::timeout_at(call_deadline.into(), session.write(config, statement, input.max_rows_affected))
                .await.map_err(|_| before_send_timeout())?
        }) {
            Ok(output) => output,
            Err(error) => return before_commit(operation, call, fenced, Some(&session), error),
        };
        let Some(fenced) = fenced else {
            return match executor.block_on(session.commit(call_deadline)) {
                Ok(()) => completed(call, &session, output),
                Err(CommitFailure::RolledBack(error) | CommitFailure::Unknown(error)) =>
                    write_failure(operation, call, Some(&session), error),
            };
        };
        match fenced.fence.dispatch(|deadline| executor.block_on(session.commit(call_deadline.min(deadline)))) {
            Ok(Ok(())) => completed(call, &session, output),
            Ok(Err(CommitFailure::Unknown(error))) => uncertain(call, Some(&session), error),
            Ok(Err(CommitFailure::RolledBack(error))) => {
                // A lost checkpoint can make the next attempt uncertain; it cannot authorize a write.
                let _ = fenced.fence.record_can_resend();
                if fenced.has_prior_send && error.branch.is_some() {
                    return uncertain(call, Some(&session), earlier_commit());
                }
                write_failure(operation, call, Some(&session), error)
            }
            Err(_) => checkpoint_retry(
                "MySQL rolled back before COMMIT because the dispatch checkpoint failed or its write window ended",
            ),
        }
    }).unwrap_or_else(|error| before_commit(operation, call, fenced, None, error))
}

fn before_send_timeout() -> DatabaseFailure {
    DatabaseFailure::retry(
        FailureKind::Transport,
        "MySQL call ended before COMMIT was sent",
    )
}

fn before_commit(
    operation: &'static str,
    call: &Call<'_>,
    fenced: Option<FencedCommit<'_>>,
    session: Option<&Session>,
    error: DatabaseFailure,
) -> WriteAttempt {
    if let Some(fenced) = fenced {
        if fenced.has_prior_send {
            if error.branch.is_some() {
                return uncertain(call, session, earlier_commit());
            }
        } else {
            // A lost checkpoint may make the next attempt uncertain; no write was committed here.
            let _ = fenced.fence.record_not_sent();
        }
    }
    write_failure(operation, call, session, error)
}

fn write_failure(
    operation: &'static str,
    call: &Call<'_>,
    session: Option<&Session>,
    error: DatabaseFailure,
) -> WriteAttempt {
    match error.branch {
        Some(branch) => {
            let receipt = receipt(call, session, Some(&error));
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
    MutationAttempt::branch(
        "completed",
        output,
        receipt(call, Some(session), None),
        None,
    )
}

fn uncertain(call: &Call<'_>, session: Option<&Session>, error: DatabaseFailure) -> WriteAttempt {
    let receipt = receipt(call, session, Some(&error));
    MutationAttempt::uncertain(
        StatementExecution::default(),
        error.into_sdk(NON_IDEMPOTENT),
        receipt,
    )
}

fn earlier_commit() -> DatabaseFailure {
    DatabaseFailure::retry(
        FailureKind::Transport,
        "An earlier MySQL attempt may have committed the statement",
    )
}

fn checkpoint_retry(message: &'static str) -> WriteAttempt {
    MutationAttempt::retry(
        Failure::new(FailureKind::Availability, "mysql", NON_IDEMPOTENT, message),
        0.0,
    )
}

fn check_provider(provider: &str) -> Result<(), ValidationError> {
    if provider != "mysql" {
        return Err(ValidationError::new("MySQL connection provider differs"));
    }
    Ok(())
}

fn is_zero(value: &usize) -> bool {
    *value == 0
}
