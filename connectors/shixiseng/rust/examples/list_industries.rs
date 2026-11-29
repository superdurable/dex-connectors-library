// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_shixiseng::{
    Client, ListIndustriesInput, ListIndustriesOperation, ListIndustriesOutput,
    new_list_industries_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "shixiseng";

// dex:group group-id:industries group-label:"Industries"
// dex:explanation text:"Return the industry labels."
struct ReturnIndustries;

impl Step for ReturnIndustries {
    type Input = QueryResult<Option<ListIndustriesOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListIndustriesFlow {
    query: QueryStep<ListIndustriesInput, ListIndustriesOperation>,
    complete: ReturnIndustries,
}

impl ListIndustriesFlow {
    fn new(operation: ListIndustriesOperation) -> Result<Self, ValidationError> {
        let complete = ReturnIndustries;
        let config = QueryStepConfig::new(
            "ListIndustries",
            StepAnnotations::new("industries", "Industries", "Read the industry labels."),
            operation,
            ConnectionRef::new("shixiseng", CONNECTION_NAME),
            |input: &ListIndustriesInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_industries_step(config)?,
            complete,
        })
    }
}

impl Flow for ListIndustriesFlow {
    type StartInput = ListIndustriesInput;

    fn flow_type(&self) -> &'static str {
        "RustShixisengListIndustries"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListIndustriesFlow::new(client.list_industries())?)
}

#[test]
fn retries_and_returns_only_metadata() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new());
    let client = provider.client()?;
    let result: ListIndustriesOutput = support::read_once(
        || ListIndustriesFlow::new(client.list_industries()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
