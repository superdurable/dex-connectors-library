// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_pipedrive::{
    Client, ObjectPage, SearchObjectsInput, SearchObjectsOperation, new_search_objects_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::{collections::BTreeMap, error::Error, sync::Arc};

const CONNECTION_NAME: &str = "pipedrive";

// dex:group group-id:pipedrive-records group-label:"Pipedrive records"
// dex:explanation text:"Return the record data provided by the Pipedrive query."
struct ReturnRecords;

impl Step for ReturnRecords {
    type Input = QueryResult<Option<ObjectPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct SearchObjectsFlow {
    query: QueryStep<SearchObjectsInput, SearchObjectsOperation>,
    complete: ReturnRecords,
}

impl SearchObjectsFlow {
    fn new(operation: SearchObjectsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnRecords;
        let config = QueryStepConfig::new(
            "SearchObjects",
            StepAnnotations::new(
                "pipedrive-records",
                "Pipedrive records",
                "Search one page of Pipedrive records on the selected fields.",
            ),
            operation,
            ConnectionRef::new("pipedrive", CONNECTION_NAME),
            |input: &SearchObjectsInput| input.clone(),
            BTreeMap::from([("searched".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_search_objects_step(config)?,
            complete,
        })
    }
}

impl Flow for SearchObjectsFlow {
    type StartInput = SearchObjectsInput;

    fn flow_type(&self) -> &'static str {
        "RustPipedriveSearchObjects"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SearchObjectsFlow::new(client.search_objects())?)
}

#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProvider::new("searchObjects-success")?;
    let client = fixture.client()?;
    let result: ObjectPage = support::read_once(
        || SearchObjectsFlow::new(client.search_objects()),
        fixture.input(),
    )?;
    fixture.verify(result);
    Ok(())
}
