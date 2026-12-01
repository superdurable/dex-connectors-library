// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

#[cfg(test)]
#[path = "../tests/support/commit_disconnect.rs"]
mod commit_disconnect;

use dex_connector_postgresql::{
    Client, ExecuteStatementInput, ExecuteStatementOperation, StatementExecution,
    new_execute_statement_step,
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
struct Refund {
    order_id: String,
    amount_usd: String,
}

// dex:group group-id:refund-ledger group-label:"Refund ledger"
// dex:explanation text:"Return the ledger insert outcome, including an existing order."
struct ReturnRefundWrite;

impl Step for ReturnRefundWrite {
    type Input = MutationResult<Option<StatementExecution>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct RecordRefundFlow {
    insert: MutationStep<Refund, ExecuteStatementOperation>,
    complete: ReturnRefundWrite,
}

impl RecordRefundFlow {
    fn new(operation: ExecuteStatementOperation) -> Result<Self, ValidationError> {
        let complete = ReturnRefundWrite;
        let config = MutationStepConfig::new(
            "InsertRefund",
            StepAnnotations::new(
                "refund-ledger",
                "Refund ledger",
                "Insert one refund for the order if it is missing.",
            ),
            operation,
            ConnectionRef::new("postgresql", CONNECTION_NAME),
            |input: &Refund| {
                ExecuteStatementInput {
                statement: "insert into refund_ledger (order_id, amount_usd, idempotency_key) \
                    values ($1, $2, $3) on conflict (order_id) do nothing returning refund_id, amount_usd".into(),
                parameters: vec![json!(input.order_id), json!(input.amount_usd)],
                idempotency_key_placeholder: 3,
                max_rows_affected: Some(1),
            }
            },
            BTreeMap::from([("completed".into(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            insert: new_execute_statement_step(config)?,
            complete,
        })
    }
}

impl Flow for RecordRefundFlow {
    type StartInput = Refund;

    fn flow_type(&self) -> &'static str {
        "RustPostgresqlRecordRefund"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.insert).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(RecordRefundFlow::new(client.execute_statement())?)
}

#[test]
#[ignore = "requires Dex and a plaintext PostgreSQL fixture on loopback with the refund ledger schema"]
fn dex_retries_a_lost_commit_acknowledgement_without_duplicating_the_refund()
-> Result<(), Box<dyn Error>> {
    use dex_connector_postgresql::QueryRowsInput;
    use dex_connectors_sdk::{Call, CallId, OperationRef, Query, QueryAttempt};
    use std::time::{SystemTime, UNIX_EPOCH};

    assert_eq!(
        std::env::var("POSTGRESQL_CONNECTOR_TEST_HOST")?,
        "127.0.0.1"
    );
    assert_eq!(
        std::env::var("POSTGRESQL_CONNECTOR_TEST_SSL_MODE")?,
        "disable"
    );
    let proxy = commit_disconnect::CommitDisconnect::start(
        std::env::var("POSTGRESQL_CONNECTOR_TEST_PORT")?.parse()?,
        true,
    );
    let proxied = support::postgresql_fixture_on_port(Some(proxy.port()))?;
    let direct = support::postgresql_fixture()?;
    let first_refund = Refund {
        order_id: format!(
            "dex-rust-write-{}",
            SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos()
        ),
        amount_usd: "81.50".into(),
    };
    let created: StatementExecution = support::read_once(
        || RecordRefundFlow::new(direct.execute_statement()),
        first_refund,
    )?;
    assert_eq!(created.command, "INSERT");
    assert_eq!(created.rows_affected, 1);
    assert_eq!(created.rows[0]["amount_usd"], "81.50");
    let refund = Refund {
        order_id: format!(
            "dex-rust-lost-ack-{}",
            SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos()
        ),
        amount_usd: "81.50".into(),
    };
    let output: StatementExecution = support::read_once(
        || RecordRefundFlow::new(proxied.execute_statement()),
        refund.clone(),
    )?;
    proxy.confirm_commit();
    assert_eq!(
        output.rows_affected, 0,
        "the retried INSERT found the committed refund"
    );
    let call = Call::new(
        CallId::new("c716703b-2708-47cc-b95f-d49bc4910dc3"),
        ConnectionRef::new("postgresql", CONNECTION_NAME),
        OperationRef::new("postgresql", "query"),
    )?;
    let stored = direct.query_rows().invoke(&call, &QueryRowsInput {
        statement: "select count(*) as entries, min(amount_usd) as amount from refund_ledger where order_id = $1".into(),
        parameters: vec![json!(refund.order_id)],
    });
    let QueryAttempt::Branch { branch, value, .. } = stored else {
        return Err("Confirmed refund lookup did not complete".into());
    };
    assert_eq!(branch, "completed");
    assert_eq!(json!(value.rows), json!([{"entries":"1","amount":"81.50"}]));
    Ok(())
}
