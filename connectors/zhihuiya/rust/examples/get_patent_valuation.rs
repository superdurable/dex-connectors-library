// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_zhihuiya::{
    Client, GetPatentValuationInput, GetPatentValuationOperation, GetPatentValuationOutput,
    new_get_patent_valuation_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "zhihuiya";

// dex:group group-id:valuations group-label:"Valuations"
// dex:explanation text:"Return the patent valuation."
struct ReturnValuation;

impl Step for ReturnValuation {
    type Input = QueryResult<Option<GetPatentValuationOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetPatentValuationFlow {
    query: QueryStep<GetPatentValuationInput, GetPatentValuationOperation>,
    complete: ReturnValuation,
}

impl GetPatentValuationFlow {
    fn new(operation: GetPatentValuationOperation) -> Result<Self, ValidationError> {
        let complete = ReturnValuation;
        let config = QueryStepConfig::new(
            "GetPatentValuation",
            StepAnnotations::new("valuations", "Valuations", "Read the patent valuation."),
            operation,
            ConnectionRef::new("zhihuiya", CONNECTION_NAME),
            |input: &GetPatentValuationInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_patent_valuation_step(config)?,
            complete,
        })
    }
}

impl Flow for GetPatentValuationFlow {
    type StartInput = GetPatentValuationInput;

    fn flow_type(&self) -> &'static str {
        "RustZhihuiyaGetPatentValuation"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetPatentValuationFlow::new(client.get_patent_valuation())?)
}

#[test]
fn retries_and_returns_patent_valuation() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new());
    let client = provider.client()?;
    let result: GetPatentValuationOutput = support::read_once(
        || GetPatentValuationFlow::new(client.get_patent_valuation()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
