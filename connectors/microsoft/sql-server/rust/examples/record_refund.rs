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
                statement: "INSERT INTO dbo.refund_ledger (order_id, amount_usd, idempotency_key) \
                    OUTPUT inserted.refund_id AS refund_id, inserted.amount_usd AS amount_usd \
                    SELECT @p1, CAST(@p2 AS DECIMAL(12,2)), CAST(@p3 AS UNIQUEIDENTIFIER) \
                    WHERE NOT EXISTS (SELECT 1 FROM dbo.refund_ledger WITH (UPDLOCK,HOLDLOCK) WHERE order_id = @p1)".into(),
                parameters: vec![input.order_id.into(), input.amount_usd.into()],
                idempotency_key_placeholder: 3,
                max_rows_affected: Some(1),
                returns_output_rows: true,
            },
        )?;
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

struct RecordRefundFlow<Operation> {
    record: RecordRefund<Operation>,
}

impl<Operation: Mutation<Input = ExecuteStatementInput, Output = StatementExecution> + 'static> Flow
    for RecordRefundFlow<Operation>
{
    type StartInput = RefundRequest;

    fn flow_type(&self) -> &'static str {
        "RustSqlServerRecordRefund"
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

#[test]
#[ignore = "requires real Dex and the scripted TDS fixture"]
fn retries_lost_commit_reply_and_records_one_refund() -> Result<(), Box<dyn Error>> {
    let client = support::fixture::client()?;
    let order_id = format!("sql-server-rust-retry-{}", uuid::Uuid::new_v4());
    let output = record_once(&client, &order_id)?;
    assert_eq!(output.rows_affected, 0);
    assert_eq!(
        write::scalar(
            &client,
            "SELECT amount_usd FROM dbo.refund_ledger WHERE order_id = @p1",
            &order_id,
            "amount_usd"
        ),
        "81.50"
    );
    Ok(())
}

#[test]
#[ignore = "requires real Dex and a dedicated SQL Server ledger"]
fn commits_native_refund_with_output_rows() -> Result<(), Box<dyn Error>> {
    let client = support::fixture::client()?;
    let order_id = format!("sql-server-rust-{}", uuid::Uuid::new_v4());
    let first = record_once(&client, &order_id)?;
    assert_eq!(first.rows_affected, 1);
    assert_eq!(first.columns[0].type_name, "BIGINT");
    assert_eq!(first.rows[0]["amount_usd"], "81.50");
    let duplicate = record_once(&client, &order_id)?;
    assert_eq!(duplicate.rows_affected, 0);
    assert!(duplicate.rows.is_empty());
    Ok(())
}

#[cfg(test)]
fn record_once(client: &Arc<Client>, order_id: &str) -> Result<StatementExecution, Box<dyn Error>> {
    support::read_once(
        || {
            Ok(RecordRefundFlow {
                record: RecordRefund {
                    operation: client.execute_statement(),
                },
            })
        },
        RefundRequest {
            order_id: order_id.into(),
            amount_usd: "81.50".into(),
        },
    )
}
