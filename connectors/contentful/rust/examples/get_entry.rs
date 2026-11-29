// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_contentful::{
    Client, GetEntryInput, GetEntryOperation, GetEntryOutput, new_get_entry_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "contentful";

// dex:group group-id:contentful group-label:"Contentful"
// dex:explanation text:"Return the getEntry result."
struct ReturnGetEntryOutput;

impl Step for ReturnGetEntryOutput {
    type Input = QueryResult<Option<GetEntryOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetEntryFlow {
    query: QueryStep<GetEntryInput, GetEntryOperation>,
    complete: ReturnGetEntryOutput,
}

impl GetEntryFlow {
    fn new(operation: GetEntryOperation) -> Result<Self, ValidationError> {
        let complete = ReturnGetEntryOutput;
        let config = QueryStepConfig::new(
            "GetEntry",
            StepAnnotations::new("contentful", "Contentful", "Read a published entry."),
            operation,
            ConnectionRef::new("contentful", CONNECTION_NAME),
            |input: &GetEntryInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_entry_step(config)?,
            complete,
        })
    }
}

impl Flow for GetEntryFlow {
    type StartInput = GetEntryInput;

    fn flow_type(&self) -> &'static str {
        "RustContentfulGetEntry"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetEntryFlow::new(client.get_entry())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getEntry")?;
    let client = fixture.client()?;
    let result: GetEntryOutput = support::read_once(
        || GetEntryFlow::new(client.get_entry()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
