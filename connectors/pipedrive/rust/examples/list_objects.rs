// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_pipedrive::{
    Client, ListObjectsInput, ListObjectsOperation, ObjectPage, new_list_objects_step,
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

struct ListObjectsFlow {
    query: QueryStep<ListObjectsInput, ListObjectsOperation>,
    complete: ReturnRecords,
}

impl ListObjectsFlow {
    fn new(operation: ListObjectsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnRecords;
        let config = QueryStepConfig::new(
            "ListObjects",
            StepAnnotations::new(
                "pipedrive-records",
                "Pipedrive records",
                "List one page of full Pipedrive records and the next cursor.",
            ),
            operation,
            ConnectionRef::new("pipedrive", CONNECTION_NAME),
            |input: &ListObjectsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_objects_step(config)?,
            complete,
        })
    }
}

impl Flow for ListObjectsFlow {
    type StartInput = ListObjectsInput;

    fn flow_type(&self) -> &'static str {
        "RustPipedriveListObjects"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListObjectsFlow::new(client.list_objects())?)
}

#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProvider::new("listObjects-success")?;
    let client = fixture.client()?;
    let result: ObjectPage = support::read_once(
        || ListObjectsFlow::new(client.list_objects()),
        fixture.input(),
    )?;
    fixture.verify(result);
    Ok(())
}
