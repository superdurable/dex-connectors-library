// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_bocha::{
    Client, SearchWebInput, SearchWebOperation, SearchWebOutput, new_search_web_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "bocha";

// dex:group group-id:bocha group-label:"Bocha"
// dex:explanation text:"Return the searchWeb result."
struct ReturnSearchWebOutput;

impl Step for ReturnSearchWebOutput {
    type Input = QueryResult<Option<SearchWebOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct SearchWebFlow {
    query: QueryStep<SearchWebInput, SearchWebOperation>,
    complete: ReturnSearchWebOutput,
}

impl SearchWebFlow {
    fn new(operation: SearchWebOperation) -> Result<Self, ValidationError> {
        let complete = ReturnSearchWebOutput;
        let config = QueryStepConfig::new(
            "SearchWeb",
            StepAnnotations::new("bocha", "Bocha", "Search ranked public web pages."),
            operation,
            ConnectionRef::new("bocha", CONNECTION_NAME),
            |input: &SearchWebInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_search_web_step(config)?,
            complete,
        })
    }
}

impl Flow for SearchWebFlow {
    type StartInput = SearchWebInput;

    fn flow_type(&self) -> &'static str {
        "RustBochaSearchWeb"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SearchWebFlow::new(client.search_web())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("searchWeb")?;
    let client = fixture.client()?;
    let result: SearchWebOutput = support::read_once(
        || SearchWebFlow::new(client.search_web()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
