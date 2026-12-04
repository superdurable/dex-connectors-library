// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
#[path = "support/write.rs"]
mod write;

use dex_connector_microsoft_sql_server::{Client, ExecuteStatementInput, StatementExecution};
use dex_connectors_sdk::Mutation;
use dex_connectors_sdk::dex_sdk::{
    Context, Flow, HandlerResult, Step, StepDecision, StepList, StepOptions,
};
use serde::{Deserialize, Serialize};
use std::{error::Error, sync::Arc};

const CONNECTION_NAME: &str = "microsoft-sql-server";

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct DailyAdjustment {
    refund_date: String,
    amount_usd: String,
}

// dex:group group-id:refund-ledger group-label:"Refund ledger"
// dex:explanation text:"Apply the relative adjustment once and fail for reconciliation if COMMIT is unconfirmed."
struct AddAdjustment<Operation> {
    operation: Operation,
}

impl<Operation: Mutation<Input = ExecuteStatementInput, Output = StatementExecution> + 'static> Step
    for AddAdjustment<Operation>
{
    type Input = DailyAdjustment;

    fn options(&self) -> StepOptions<Self::Input> {
        support::step_options(self.operation.definition().step_defaults)
    }

    fn execute(&self, context: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let result = write::mutate(
            &self.operation,
            context,
            &ExecuteStatementInput {
                statement: "UPDATE dbo.refund_daily_totals SET total_usd = total_usd + CAST(@p2 AS DECIMAL(12,2)) \
                    WHERE refund_date = CAST(@p1 AS date)".into(),
                parameters: vec![input.refund_date.into(), input.amount_usd.into()],
                idempotency_key_placeholder: 0,
                max_rows_affected: Some(1),
                returns_output_rows: false,
            },
        )?;
        // An uncertain COMMIT requires reconciliation before resubmitting the adjustment.
        if result.branch == "uncertain" {
            return Ok(StepDecision::force_fail(
                "SQL Server commit is uncertain. Reconcile the daily total before resubmitting.",
            ));
        }
        if result.branch == "completed" {
            return Ok(StepDecision::graceful_complete(result.value));
        }
        Ok(StepDecision::force_fail(format!(
            "SQL Server write selected {}: {}",
            result.branch,
            result
                .failure
                .as_ref()
                .map_or("no reported failure", |failure| failure.message.as_str())
        )))
    }
}

struct AddToDailyTotalFlow<Operation> {
    adjust: AddAdjustment<Operation>,
}

impl<Operation: Mutation<Input = ExecuteStatementInput, Output = StatementExecution> + 'static> Flow
    for AddToDailyTotalFlow<Operation>
{
    type StartInput = DailyAdjustment;

    fn flow_type(&self) -> &'static str {
        "RustSqlServerAddToDailyTotal"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.adjust)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(AddToDailyTotalFlow {
        adjust: AddAdjustment {
            operation: client.execute_statement_non_idempotent(),
        },
    })
}

#[cfg(test)]
use dex_connectors_sdk::{
    Call, CallId, FailureKind, IdempotencyKey, MutationAttempt, MutationDefinition,
};
#[cfg(test)]
use std::sync::{
    Mutex,
    atomic::{AtomicUsize, Ordering},
};
#[cfg(test)]
static WORKER_TEST: Mutex<()> = Mutex::new(());

#[cfg(test)]
struct ObserveCommit {
    operation: dex_connector_microsoft_sql_server::ExecuteStatementNonIdempotentOperation,
    attempts: Arc<AtomicUsize>,
    lose_result: bool,
}

#[cfg(test)]
impl Mutation for ObserveCommit {
    type Input = ExecuteStatementInput;
    type Output = StatementExecution;

    fn definition(&self) -> MutationDefinition {
        self.operation.definition()
    }

    fn idempotency_key(&self, id: &CallId, input: &Self::Input) -> IdempotencyKey {
        self.operation.idempotency_key(id, input)
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<StatementExecution> {
        let result = self.operation.invoke(call, input);
        let attempt = self.attempts.fetch_add(1, Ordering::SeqCst);
        if self.lose_result {
            assert!(matches!(&result, MutationAttempt::Uncertain { .. }));
            if attempt == 0
                && let MutationAttempt::Uncertain { failure, .. } = result
            {
                // Simulate the Step result being lost after the dispatch claim reached Dex.
                return MutationAttempt::retry(failure, 0.0);
            }
        } else if attempt == 0 {
            assert!(
                matches!(&result, MutationAttempt::Retry { failure, .. } if failure.kind == FailureKind::Conflict)
            );
        }
        result
    }
}

#[test]
#[ignore = "requires real Dex and the scripted TDS fixture"]
fn preserves_fence_when_dex_retries_after_an_unknown_commit() -> Result<(), Box<dyn Error>> {
    use dex_connectors_sdk::dex_sdk::FlowStatus;
    let _guard = WORKER_TEST.lock().unwrap();
    let client = support::fixture::client()?;
    let date = "2026-12-04";
    let before = daily_total_cents(&client, date);
    let attempts = Arc::new(AtomicUsize::new(0));
    let result = support::run_once(
        || Ok(observed_flow(&client, &attempts, true)),
        adjustment(date),
    )?;
    assert_eq!(result.status(), FlowStatus::Failed);
    assert!(
        result
            .error_message()
            .unwrap_or_default()
            .contains("Reconcile the daily total")
    );
    assert_eq!(attempts.load(Ordering::SeqCst), 2);
    assert_eq!(daily_total_cents(&client, date), before + 1700);
    Ok(())
}

#[test]
#[ignore = "requires real Dex and the scripted TDS fixture"]
fn retries_fenced_write_when_commit_definitely_rolled_back() -> Result<(), Box<dyn Error>> {
    let _guard = WORKER_TEST.lock().unwrap();
    let client = support::fixture::client()?;
    let date = "2026-12-05";
    let before = daily_total_cents(&client, date);
    let attempts = Arc::new(AtomicUsize::new(0));
    let output: StatementExecution = support::read_once(
        || Ok(observed_flow(&client, &attempts, false)),
        adjustment(date),
    )?;
    assert_eq!(output.rows_affected, 1);
    assert_eq!(attempts.load(Ordering::SeqCst), 2);
    assert_eq!(daily_total_cents(&client, date), before + 1700);
    Ok(())
}

#[test]
#[ignore = "requires real Dex and a dedicated SQL Server ledger"]
fn commits_native_daily_total_once() -> Result<(), Box<dyn Error>> {
    let _guard = WORKER_TEST.lock().unwrap();
    let client = support::fixture::client()?;
    let date = "2026-12-01";
    let before = daily_total_cents(&client, date);
    let output: StatementExecution = support::read_once(
        || {
            Ok(AddToDailyTotalFlow {
                adjust: AddAdjustment {
                    operation: client.execute_statement_non_idempotent(),
                },
            })
        },
        adjustment(date),
    )?;
    assert_eq!(output.rows_affected, 1);
    assert_eq!(daily_total_cents(&client, date), before + 1700);
    Ok(())
}

#[cfg(test)]
fn observed_flow(
    client: &Arc<Client>,
    attempts: &Arc<AtomicUsize>,
    lose_result: bool,
) -> AddToDailyTotalFlow<ObserveCommit> {
    AddToDailyTotalFlow {
        adjust: AddAdjustment {
            operation: ObserveCommit {
                operation: client.execute_statement_non_idempotent(),
                attempts: Arc::clone(attempts),
                lose_result,
            },
        },
    }
}

#[cfg(test)]
fn adjustment(date: &str) -> DailyAdjustment {
    DailyAdjustment {
        refund_date: date.into(),
        amount_usd: "17.00".into(),
    }
}

#[cfg(test)]
fn daily_total_cents(client: &Arc<Client>, date: &str) -> i64 {
    let total = write::scalar(
        client,
        "SELECT total_usd FROM dbo.refund_daily_totals WHERE refund_date = @p1",
        date,
        "total_usd",
    );
    total.as_str().unwrap().replace('.', "").parse().unwrap()
}
