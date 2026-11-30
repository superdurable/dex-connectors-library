// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_basecamp::{
    ListPeopleInput, ListPeopleOperation, PeoplePage, ResourceQueries, new_list_people_step,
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
struct ReturnPeoplePage;

impl Step for ReturnPeoplePage {
    type Input = QueryResult<Option<PeoplePage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListPeopleFlow {
    query: QueryStep<ListPeopleInput, ListPeopleOperation>,
    complete: ReturnPeoplePage,
}

impl ListPeopleFlow {
    fn new(operation: ListPeopleOperation) -> Result<Self, ValidationError> {
        let complete = ReturnPeoplePage;
        let config = QueryStepConfig::new(
            "ListPeople",
            StepAnnotations::new(
                "basecamp-resources",
                "Basecamp resources",
                "List the people visible in the selected account.",
            ),
            operation,
            ConnectionRef::new("basecamp", CONNECTION_NAME),
            |input: &ListPeopleInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_people_step(config)?,
            complete,
        })
    }
}

impl Flow for ListPeopleFlow {
    type StartInput = ListPeopleInput;

    fn flow_type(&self) -> &'static str {
        "RustBasecampListPeople"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let queries = ResourceQueries::from_project(&project, CONNECTION_NAME)?;
    support::serve(ListPeopleFlow::new(queries.list_people())?)
}

#[test]
fn read_resource_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("listPeople-success")?;
    let queries = provider.client()?;
    let result: PeoplePage = support::read_once(
        || ListPeopleFlow::new(queries.list_people()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
