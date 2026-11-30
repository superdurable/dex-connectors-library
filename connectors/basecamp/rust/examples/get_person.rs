// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_basecamp::{
    GetPersonInput, GetPersonOperation, Person, ResourceQueries, new_get_person_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::{collections::BTreeMap, error::Error};

const CONNECTION_NAME: &str = "basecamp";

// dex:group group-id:basecamp-resources group-label:"Basecamp resources"
// dex:explanation text:"Return the selected Basecamp resources to the caller."
struct ReturnPerson;

impl Step for ReturnPerson {
    type Input = QueryResult<Option<Person>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetPersonFlow {
    query: QueryStep<GetPersonInput, GetPersonOperation>,
    complete: ReturnPerson,
}

impl GetPersonFlow {
    fn new(operation: GetPersonOperation) -> Result<Self, ValidationError> {
        let complete = ReturnPerson;
        let config = QueryStepConfig::new(
            "GetPerson",
            StepAnnotations::new(
                "basecamp-resources",
                "Basecamp resources",
                "Read the selected person’s visible profile.",
            ),
            operation,
            ConnectionRef::new("basecamp", CONNECTION_NAME),
            |input: &GetPersonInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_person_step(config)?,
            complete,
        })
    }
}

impl Flow for GetPersonFlow {
    type StartInput = GetPersonInput;

    fn flow_type(&self) -> &'static str {
        "RustBasecampGetPerson"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let queries = ResourceQueries::from_project(&project, CONNECTION_NAME)?;
    support::serve(GetPersonFlow::new(queries.get_person())?)
}

#[test]
fn read_resource_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("getPerson-success")?;
    let queries = provider.client()?;
    let result: Person = support::read_once(
        || GetPersonFlow::new(queries.get_person()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
