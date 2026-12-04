// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_enlvon::{
    Client, SearchPoliciesInput, SearchPoliciesOperation, SearchPoliciesOutput,
    new_search_policies_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "enlvon";

// dex:group group-id:enlvon group-label:"Enlvon"
// dex:explanation text:"Return the searchPolicies result."
struct ReturnSearchPoliciesOutput;

impl Step for ReturnSearchPoliciesOutput {
    type Input = QueryResult<Option<SearchPoliciesOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct SearchPoliciesFlow {
    query: QueryStep<SearchPoliciesInput, SearchPoliciesOperation>,
    complete: ReturnSearchPoliciesOutput,
}

impl SearchPoliciesFlow {
    fn new(operation: SearchPoliciesOperation) -> Result<Self, ValidationError> {
        let complete = ReturnSearchPoliciesOutput;
        let config = QueryStepConfig::new(
            "SearchPolicies",
            StepAnnotations::new(
                "enlvon",
                "Enlvon",
                "Search the electricity policy directory.",
            ),
            operation,
            ConnectionRef::new("enlvon", CONNECTION_NAME),
            |input: &SearchPoliciesInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_search_policies_step(config)?,
            complete,
        })
    }
}

impl Flow for SearchPoliciesFlow {
    type StartInput = SearchPoliciesInput;

    fn flow_type(&self) -> &'static str {
        "RustEnlvonSearchPolicies"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SearchPoliciesFlow::new(client.search_policies())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("searchPolicies")?;
    let client = fixture.client()?;
    let result: SearchPoliciesOutput = support::read_once(
        || SearchPoliciesFlow::new(client.search_policies()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
