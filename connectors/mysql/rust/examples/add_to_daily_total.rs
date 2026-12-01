// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
#[path = "support/write.rs"]
mod write;

use dex_connector_mysql::{Client, ExecuteStatementInput, StatementExecution};
use dex_connectors_sdk::Mutation;
use dex_connectors_sdk::dex_sdk::{
    Context, Flow, HandlerResult, Step, StepDecision, StepList, StepOptions,
};
use serde::{Deserialize, Serialize};
use std::{error::Error, sync::Arc};

const CONNECTION_NAME: &str = "mysql";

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
                statement: "INSERT INTO refund_daily_totals (refund_date, total_usd) VALUES (?, ?) ON DUPLICATE KEY UPDATE total_usd = total_usd + VALUES(total_usd)".into(),
                parameters: vec![input.refund_date.into(), input.amount_usd.into()],
                idempotency_key_placeholder: 0,
                max_rows_affected: Some(2),
            },
        )?;
        // An uncertain COMMIT requires reconciliation before resubmitting the adjustment.
        if result.branch == "uncertain" {
            return Ok(StepDecision::force_fail(
                "MySQL commit is uncertain. Reconcile the daily total before resubmitting.",
            ));
        }
        if result.branch == "completed" {
            return Ok(StepDecision::graceful_complete(result.value));
        }
        Ok(StepDecision::force_fail(format!(
            "MySQL write selected {}: {}",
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
        "RustMysqlAddToDailyTotal"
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
#[path = "support/commit_relay.rs"]
mod commit_relay;

#[cfg(test)]
static WORKER_TEST: std::sync::Mutex<()> = std::sync::Mutex::new(());

#[test]
#[ignore = "requires a local Dex server and native loopback MySQL"]
fn preserves_the_fence_across_a_dex_retry_after_lost_commit_reply() -> Result<(), Box<dyn Error>> {
    use commit_relay::{CommitRelay, Fault};
    use dex_connectors_sdk::{
        Call, CallId, IdempotencyKey, MutationAttempt, MutationDefinition, dex_sdk::FlowStatus,
    };
    use std::sync::atomic::{AtomicUsize, Ordering};

    struct LoseFirstOutcome<M> {
        inner: M,
        attempts: Arc<AtomicUsize>,
    }

    impl<M: Mutation<Input = ExecuteStatementInput, Output = StatementExecution>> Mutation
        for LoseFirstOutcome<M>
    {
        type Input = ExecuteStatementInput;
        type Output = StatementExecution;

        fn definition(&self) -> MutationDefinition {
            self.inner.definition()
        }

        fn idempotency_key(&self, call_id: &CallId, input: &Self::Input) -> IdempotencyKey {
            self.inner.idempotency_key(call_id, input)
        }

        fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
            let outcome = self.inner.invoke(call, input);
            let MutationAttempt::Uncertain { failure, .. } = &outcome else {
                panic!("expected an unconfirmed COMMIT on this attempt");
            };
            if self.attempts.fetch_add(1, Ordering::SeqCst) == 0 {
                // Reproduce Dex retrying after the first outcome was lost.
                MutationAttempt::retry(failure.clone(), 0.0)
            } else {
                outcome
            }
        }
    }

    let _worker_test = WORKER_TEST
        .lock()
        .unwrap_or_else(|poisoned| poisoned.into_inner());
    let port = std::env::var("MYSQL_CONNECTOR_TEST_PORT")?.parse()?;
    let relay = CommitRelay::start(port, Fault::DropReply, false)?;
    let (proxied, _) = support::fixture::refund_fixture(Some(relay.port()))?;
    let (direct, _) = support::fixture::refund_fixture(None)?;
    let date = unused_date()?;
    let attempts = Arc::new(AtomicUsize::new(0));
    let result = support::run_once(
        || {
            Ok(AddToDailyTotalFlow {
                adjust: AddAdjustment {
                    operation: LoseFirstOutcome {
                        inner: proxied.execute_statement_non_idempotent(),
                        attempts: attempts.clone(),
                    },
                },
            })
        },
        DailyAdjustment {
            refund_date: date.clone(),
            amount_usd: "17.30".into(),
        },
    )?;
    assert_eq!(
        result.status(),
        FlowStatus::Failed,
        "{:?}",
        result.error_message()
    );
    assert!(
        result
            .error_message()
            .is_some_and(|message| message.contains("Reconcile the daily total")),
        "{:?}",
        result.error_message()
    );
    assert_eq!(attempts.load(Ordering::SeqCst), 2);
    relay.confirm()?;
    assert_eq!(daily_total(&direct, &date), "17.30");
    Ok(())
}

#[test]
#[ignore = "requires a local Dex server and native loopback MySQL"]
fn retries_when_commit_reply_proves_the_transaction_rolled_back() -> Result<(), Box<dyn Error>> {
    use commit_relay::{CommitRelay, Fault};

    let _worker_test = WORKER_TEST
        .lock()
        .unwrap_or_else(|poisoned| poisoned.into_inner());
    let port = std::env::var("MYSQL_CONNECTOR_TEST_PORT")?.parse()?;
    let relay = CommitRelay::start(port, Fault::RollbackThenReject, true)?;
    let (proxied, _) = support::fixture::refund_fixture(Some(relay.port()))?;
    let (direct, _) = support::fixture::refund_fixture(None)?;
    let date = unused_date()?;
    let output: StatementExecution = support::read_once(
        || {
            Ok(AddToDailyTotalFlow {
                adjust: AddAdjustment {
                    operation: proxied.execute_statement_non_idempotent(),
                },
            })
        },
        DailyAdjustment {
            refund_date: date.clone(),
            amount_usd: "17.30".into(),
        },
    )?;
    relay.confirm()?;
    assert_eq!(output.rows_affected, 1);
    assert_eq!(daily_total(&direct, &date), "17.30");
    Ok(())
}

#[cfg(test)]
fn daily_total(client: &Arc<Client>, date: &str) -> serde_json::Value {
    write::scalar(
        client,
        "SELECT total_usd AS val FROM refund_daily_totals WHERE refund_date = ?",
        date,
    )
}

#[cfg(test)]
fn unused_date() -> Result<String, Box<dyn Error>> {
    use std::time::{SystemTime, UNIX_EPOCH};
    let now = SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos();
    let date = chrono::NaiveDate::from_ymd_opt(6000, 1, 1).unwrap()
        + chrono::Days::new((now % 900_000) as u64);
    Ok(date.to_string())
}
