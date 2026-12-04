// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_coda::{Client, GetRowInput, GetRowOperation, GetRowOutput, new_get_row_step};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "coda";

// dex:group group-id:coda group-label:"Coda"
// dex:explanation text:"Return the getRow result."
struct ReturnGetRowOutput;

impl Step for ReturnGetRowOutput {
    type Input = QueryResult<Option<GetRowOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetRowFlow {
    query: QueryStep<GetRowInput, GetRowOperation>,
    complete: ReturnGetRowOutput,
}

impl GetRowFlow {
    fn new(operation: GetRowOperation) -> Result<Self, ValidationError> {
        let complete = ReturnGetRowOutput;
        let config = QueryStepConfig::new(
            "GetRow",
            StepAnnotations::new("coda", "Coda", "Read one table row."),
            operation,
            ConnectionRef::new("coda", CONNECTION_NAME),
            |input: &GetRowInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_row_step(config)?,
            complete,
        })
    }
}

impl Flow for GetRowFlow {
    type StartInput = GetRowInput;

    fn flow_type(&self) -> &'static str {
        "RustCodaGetRow"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetRowFlow::new(client.get_row())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getRow")?;
    let client = fixture.client()?;
    let result: GetRowOutput = support::read_once(
        || GetRowFlow::new(client.get_row()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
