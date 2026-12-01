// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_mysql::{Client, QueryRowsInput, QueryRowsOperation};
use dex_connectors_sdk::dex_sdk::{
    Context, Flow, HandlerError, HandlerResult, Step, StepDecision, StepList, StepOptions,
};
use dex_connectors_sdk::{
    ConnectionRef, Query, QueryResult, StepAttempt, dex_retry_error, run_query,
};
use serde::{Deserialize, Serialize};
use std::{error::Error, sync::Arc};

const CONNECTION_NAME: &str = "mysql";

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct RefundLookup {
    order_id: String,
}

// dex:group group-id:refund-ledger group-label:"Refund ledger"
// dex:explanation text:"Read the ledger entry for the selected order."
struct ReadRefund {
    operation: QueryRowsOperation,
}

impl Step for ReadRefund {
    type Input = RefundLookup;

    fn options(&self) -> StepOptions<Self::Input> {
        support::step_options(self.operation.definition().step_defaults)
    }

    fn execute(&self, context: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let result = query(
            &self.operation,
            context,
            CONNECTION_NAME,
            QueryRowsInput {
                statement: "SELECT refund_id, amount_usd FROM refund_ledger WHERE order_id = ?"
                    .into(),
                parameters: vec![input.order_id.into()],
            },
        )?;
        if result.branch == "completed" {
            return Ok(StepDecision::graceful_complete(result.value));
        }
        Ok(StepDecision::force_fail(format!(
            "MySQL refund lookup selected {}",
            result.branch
        )))
    }
}

struct LookupRefundFlow {
    read: ReadRefund,
}

impl Flow for LookupRefundFlow {
    type StartInput = RefundLookup;

    fn flow_type(&self) -> &'static str {
        "RustMysqlLookupRefund"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.read)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(LookupRefundFlow {
        read: ReadRefund {
            operation: client.query_rows(),
        },
    })
}

pub(crate) fn query<Q: Query>(
    operation: &Q,
    context: &mut Context,
    connection_name: &str,
    input: Q::Input,
) -> HandlerResult<QueryResult<Option<Q::Output>>> {
    let attempt = StepAttempt::new(context);
    let call = attempt
        .new_call(
            ConnectionRef::new("mysql", connection_name),
            operation.definition().operation,
        )
        .map_err(HandlerError::from_error)?;
    run_query(operation, &call, &input)
        .into_result()
        .map_err(|retry| dex_retry_error(&retry))
}

#[test]
#[ignore = "requires a local Dex server and a native MySQL fixture"]
fn reads_a_seeded_refund_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_mysql::RowSet;

    let (client, order_id) = support::fixture::refund_fixture(None)?;
    let output: RowSet = support::read_once(
        || {
            Ok(LookupRefundFlow {
                read: ReadRefund {
                    operation: client.query_rows(),
                },
            })
        },
        RefundLookup { order_id },
    )?;
    assert_eq!(output.rows.len(), 1);
    assert_eq!(output.rows[0]["amount_usd"], "17.30");
    assert!(output.rows[0]["refund_id"].is_string());
    assert_eq!(output.columns[1].type_name, "DECIMAL");
    assert!(!output.truncated);
    Ok(())
}
