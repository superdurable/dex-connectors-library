// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_postgresql::{
    Client, ExecuteStatementInput, ExecuteStatementNonIdempotentOperation, StatementExecution,
    new_execute_statement_non_idempotent_step,
};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
    dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList},
};
use serde::{Deserialize, Serialize};
use serde_json::json;
use std::{collections::BTreeMap, error::Error, sync::Arc};

const CONNECTION_NAME: &str = "postgresql";

#[derive(Clone, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
struct RefundAdjustment {
    refund_date: String,
    amount_usd: String,
}

// dex:group group-id:refund-totals group-label:"Refund totals"
// dex:explanation text:"Return the confirmed daily total."
struct ReturnDailyTotal;

impl Step for ReturnDailyTotal {
    type Input = MutationResult<Option<StatementExecution>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct AddToDailyTotalFlow {
    add: MutationStep<RefundAdjustment, ExecuteStatementNonIdempotentOperation>,
    complete: ReturnDailyTotal,
}

impl AddToDailyTotalFlow {
    fn new(operation: ExecuteStatementNonIdempotentOperation) -> Result<Self, ValidationError> {
        let complete = ReturnDailyTotal;
        let config = MutationStepConfig::new(
            "AddToDailyTotal",
            StepAnnotations::new(
                "refund-totals",
                "Refund totals",
                "Add one adjustment to the ledger date's balance.",
            ),
            operation,
            ConnectionRef::new("postgresql", CONNECTION_NAME),
            |input: &RefundAdjustment| ExecuteStatementInput {
                statement:
                    "insert into refund_daily_totals (refund_date, total_usd) values ($1, $2) \
                    on conflict (refund_date) do update \
                    set total_usd = refund_daily_totals.total_usd + excluded.total_usd \
                    returning total_usd"
                        .into(),
                parameters: vec![json!(input.refund_date), json!(input.amount_usd)],
                idempotency_key_placeholder: 0,
                max_rows_affected: Some(1),
            },
            BTreeMap::from([("completed".into(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            add: new_execute_statement_non_idempotent_step(config)?,
            complete,
        })
    }
}

impl Flow for AddToDailyTotalFlow {
    type StartInput = RefundAdjustment;

    fn flow_type(&self) -> &'static str {
        "RustPostgresqlAddToDailyTotal"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.add).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(AddToDailyTotalFlow::new(
        client.execute_statement_non_idempotent(),
    )?)
}

#[test]
#[ignore = "requires Dex and a PostgreSQL fixture with the refund ledger schema"]
fn applies_one_relative_adjustment_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_postgresql::QueryRowsInput;
    use dex_connectors_sdk::{Call, CallId, OperationRef, Query, QueryAttempt};

    let client = support::postgresql_fixture()?;
    let date = "2078-06-22";
    let call = Call::new(
        CallId::new("d2746b32-072c-4b3c-9cfc-0b125dd522cc"),
        ConnectionRef::new("postgresql", CONNECTION_NAME),
        OperationRef::new("postgresql", "query"),
    )?;
    let previous = client.query_rows().invoke(&call, &QueryRowsInput {
        statement: "select coalesce((select total_usd from refund_daily_totals where refund_date = $1), 0) * 100 as cents".into(),
        parameters: vec![json!(date)],
    });
    let QueryAttempt::Branch { branch, value, .. } = previous else {
        return Err("Initial daily total lookup did not complete".into());
    };
    assert_eq!(branch, "completed");
    let cents: f64 = value.rows[0]["cents"].as_str().unwrap().parse()?;
    let output: StatementExecution = support::read_once(
        || AddToDailyTotalFlow::new(client.execute_statement_non_idempotent()),
        RefundAdjustment {
            refund_date: date.into(),
            amount_usd: "17.30".into(),
        },
    )?;
    assert_eq!(output.rows_affected, 1);
    let expected_total = format!("{:.2}", (cents + 1730.0) / 100.0);
    assert_eq!(output.rows[0]["total_usd"], expected_total);
    Ok(())
}
