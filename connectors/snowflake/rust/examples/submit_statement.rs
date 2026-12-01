// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_snowflake::{
    Client, StatementSubmission, SubmitStatementInput, SubmitStatementOperation,
    new_submit_statement_step,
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
struct SubmitStatementRequest {
    account_id: String,
}

// dex:group group-id:snowflake group-label:"Snowflake"
// dex:explanation text:"Complete the Flow with the selected Snowflake result."
struct CompleteSubmitStatement;

impl Step for CompleteSubmitStatement {
    type Input = MutationResult<Option<StatementSubmission>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:snowflake group-label:"Snowflake"
// dex:explanation text:"Submit one parameterized Snowflake statement."
struct PrepareSubmitStatement {
    mutation: Arc<MutationStep<SubmitStatementInput, SubmitStatementOperation>>,
}
impl Step for PrepareSubmitStatement {
    type Input = SubmitStatementRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            MutationStep<SubmitStatementInput, SubmitStatementOperation>,
        >(
            &self.mutation,
            SubmitStatementInput {
                statement: "SELECT ? AS EVENT_COUNT".into(),
                parameters: vec![dex_connector_snowflake::StatementParameter::Text(
                    input.account_id,
                )],
            },
        ))
    }
}

struct SubmitStatementFlow {
    start: PrepareSubmitStatement,
    mutation: Arc<MutationStep<SubmitStatementInput, SubmitStatementOperation>>,
    complete: CompleteSubmitStatement,
}

impl SubmitStatementFlow {
    fn new(operation: SubmitStatementOperation) -> Result<Self, ValidationError> {
        let complete = CompleteSubmitStatement;
        let config = MutationStepConfig::new(
            "SubmitStatement",
            StepAnnotations::new(
                "snowflake",
                "SubmitStatement",
                "Submit one parameterized Snowflake statement.",
            ),
            operation,
            ConnectionRef::new("snowflake", CONNECTION_NAME),
            |input: &SubmitStatementInput| input.clone(),
            BTreeMap::from([("submitted".to_owned(), BranchTarget::to(&complete))]),
        );
        let mutation = Arc::new(new_submit_statement_step(config)?);
        Ok(Self {
            start: PrepareSubmitStatement {
                mutation: mutation.clone(),
            },
            mutation,
            complete,
        })
    }
}

impl Flow for SubmitStatementFlow {
    type StartInput = SubmitStatementRequest;

    fn flow_type(&self) -> &'static str {
        "RustSnowflakeSubmitStatement"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<MutationStep<SubmitStatementInput, SubmitStatementOperation>>(&self.mutation)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SubmitStatementFlow::new(client.submit_statement())?)
}

#[test]
fn retries_and_returns_submit_statement() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("submitStatement")?;
    let client = provider.client()?;
    let result: StatementSubmission = support::read_once(
        || SubmitStatementFlow::new(client.submit_statement()),
        SubmitStatementRequest {
            account_id: provider.scenario["input"]["parameters"][0]
                .as_str()
                .ok_or("missing account parameter")?
                .into(),
        },
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
