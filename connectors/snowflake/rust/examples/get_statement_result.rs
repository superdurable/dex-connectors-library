// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_snowflake::{
    Client, GetStatementResultInput, GetStatementResultOperation, StatementResult,
    new_get_statement_result_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "snowflake";

#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct GetStatementResultRequest {
    statement_handle: String,
}

// dex:group group-id:snowflake group-label:"Snowflake"
// dex:explanation text:"Complete the Flow with the selected Snowflake result."
struct CompleteGetStatementResult;

impl Step for CompleteGetStatementResult {
    type Input = QueryResult<Option<StatementResult>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:snowflake group-label:"Snowflake"
// dex:explanation text:"Read the first partition of the selected Snowflake statement."
struct PrepareGetStatementResult {
    query: Arc<QueryStep<GetStatementResultInput, GetStatementResultOperation>>,
}
impl Step for PrepareGetStatementResult {
    type Input = GetStatementResultRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<GetStatementResultInput, GetStatementResultOperation>,
        >(
            &self.query,
            GetStatementResultInput {
                statement_handle: input.statement_handle,
                ..GetStatementResultInput::default()
            },
        ))
    }
}

struct GetStatementResultFlow {
    start: PrepareGetStatementResult,
    query: Arc<QueryStep<GetStatementResultInput, GetStatementResultOperation>>,
    complete: CompleteGetStatementResult,
}

impl GetStatementResultFlow {
    fn new(operation: GetStatementResultOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetStatementResult;
        let config = QueryStepConfig::new(
            "GetStatementResult",
            StepAnnotations::new(
                "snowflake",
                "GetStatementResult",
                "Read the first partition of the selected Snowflake statement.",
            ),
            operation,
            ConnectionRef::new("snowflake", CONNECTION_NAME),
            |input: &GetStatementResultInput| input.clone(),
            BTreeMap::from([("completed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_statement_result_step(config)?);
        Ok(Self {
            start: PrepareGetStatementResult {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetStatementResultFlow {
    type StartInput = GetStatementResultRequest;

    fn flow_type(&self) -> &'static str {
        "RustSnowflakeGetStatementResult"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetStatementResultInput, GetStatementResultOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetStatementResultFlow::new(client.get_statement_result())?)
}

#[test]
fn retries_and_returns_get_statement_result() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("getStatementResult")?;
    let client = provider.client()?;
    let result: StatementResult = support::read_once(
        || GetStatementResultFlow::new(client.get_statement_result()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
