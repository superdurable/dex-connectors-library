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
struct RefundRequest {
    order_id: String,
    amount_usd: String,
}

// dex:group group-id:refund-ledger group-label:"Refund ledger"
// dex:explanation text:"Record one repeat-safe refund for the selected order."
struct RecordRefund<Operation> {
    operation: Operation,
}

impl<Operation: Mutation<Input = ExecuteStatementInput, Output = StatementExecution> + 'static> Step
    for RecordRefund<Operation>
{
    type Input = RefundRequest;

    fn options(&self) -> StepOptions<Self::Input> {
        support::step_options(self.operation.definition().step_defaults)
    }

    fn execute(&self, context: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let result = write::mutate(
            &self.operation,
            context,
            &ExecuteStatementInput {
                statement: "INSERT INTO refund_ledger (order_id, amount_usd, idempotency_key) VALUES (?, ?, ?) ON DUPLICATE KEY UPDATE refund_id = LAST_INSERT_ID(refund_id)".into(),
                parameters: vec![input.order_id.into(), input.amount_usd.into()],
                idempotency_key_placeholder: 3,
                max_rows_affected: Some(1),
            },
        )?;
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

struct RecordRefundFlow<Operation> {
    record: RecordRefund<Operation>,
}

impl<Operation: Mutation<Input = ExecuteStatementInput, Output = StatementExecution> + 'static> Flow
    for RecordRefundFlow<Operation>
{
    type StartInput = RefundRequest;

    fn flow_type(&self) -> &'static str {
        "RustMysqlRecordRefund"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.record)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(RecordRefundFlow {
        record: RecordRefund {
            operation: client.execute_statement(),
        },
    })
}

#[cfg(test)]
#[path = "support/commit_relay.rs"]
mod commit_relay;

#[test]
#[ignore = "requires a local Dex server and native loopback MySQL"]
fn retries_lost_commit_reply_and_records_one_refund() -> Result<(), Box<dyn Error>> {
    use commit_relay::{CommitRelay, Fault};
    let port = std::env::var("MYSQL_CONNECTOR_TEST_PORT")?.parse()?;
    let relay = CommitRelay::start(port, Fault::DropReply, true)?;
    let (proxied, seed) = support::fixture::refund_fixture(Some(relay.port()))?;
    let (direct, _) = support::fixture::refund_fixture(None)?;
    let order_id = format!("{seed}-lost-commit");
    let output: StatementExecution = support::read_once(
        || {
            Ok(RecordRefundFlow {
                record: RecordRefund {
                    operation: proxied.execute_statement(),
                },
            })
        },
        RefundRequest {
            order_id: order_id.clone(),
            amount_usd: "81.50".into(),
        },
    )?;
    relay.confirm()?;
    assert_eq!(output.rows_affected, 0);
    assert_eq!(
        write::scalar(
            &direct,
            "SELECT COUNT(*) AS val FROM refund_ledger WHERE order_id = ?",
            &order_id
        ),
        "1"
    );
    assert_eq!(
        write::scalar(
            &direct,
            "SELECT amount_usd AS val FROM refund_ledger WHERE order_id = ?",
            &order_id
        ),
        "81.50"
    );
    Ok(())
}
