// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_snowflake::{
    CancelStatementInput, CancelStatementOperation, Client, StatementCancellation,
    new_cancel_statement_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "snowflake";

#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct CancelStatementRequest {
    statement_handle: String,
}

// dex:group group-id:snowflake group-label:"Snowflake"
// dex:explanation text:"Complete the Flow with the selected Snowflake result."
struct CompleteCancelStatement;

impl Step for CompleteCancelStatement {
    type Input = MutationResult<Option<StatementCancellation>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:snowflake group-label:"Snowflake"
// dex:explanation text:"Cancel the selected Snowflake statement."
struct PrepareCancelStatement {
    mutation: Arc<MutationStep<CancelStatementInput, CancelStatementOperation>>,
}
impl Step for PrepareCancelStatement {
    type Input = CancelStatementRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            MutationStep<CancelStatementInput, CancelStatementOperation>,
        >(
            &self.mutation,
            CancelStatementInput {
                statement_handle: input.statement_handle,
            },
        ))
    }
}

struct CancelStatementFlow {
    start: PrepareCancelStatement,
    mutation: Arc<MutationStep<CancelStatementInput, CancelStatementOperation>>,
    complete: CompleteCancelStatement,
}

impl CancelStatementFlow {
    fn new(operation: CancelStatementOperation) -> Result<Self, ValidationError> {
        let complete = CompleteCancelStatement;
        let config = MutationStepConfig::new(
            "CancelStatement",
            StepAnnotations::new(
                "snowflake",
                "CancelStatement",
                "Cancel the selected Snowflake statement.",
            ),
            operation,
            ConnectionRef::new("snowflake", CONNECTION_NAME),
            |input: &CancelStatementInput| input.clone(),
            BTreeMap::from([("canceled".to_owned(), BranchTarget::to(&complete))]),
        );
        let mutation = Arc::new(new_cancel_statement_step(config)?);
        Ok(Self {
            start: PrepareCancelStatement {
                mutation: mutation.clone(),
            },
            mutation,
            complete,
        })
    }
}

impl Flow for CancelStatementFlow {
    type StartInput = CancelStatementRequest;

    fn flow_type(&self) -> &'static str {
        "RustSnowflakeCancelStatement"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<MutationStep<CancelStatementInput, CancelStatementOperation>>(&self.mutation)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CancelStatementFlow::new(client.cancel_statement())?)
}

#[test]
fn retries_and_returns_cancel_statement() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("cancelStatement")?;
    let client = provider.client()?;
    let result: StatementCancellation = support::read_once(
        || CancelStatementFlow::new(client.cancel_statement()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
