// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_pipedrive::{
    CRMObject, Client, GetObjectInput, GetObjectOperation, new_get_object_step,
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
    type Input = QueryResult<Option<CRMObject>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetObjectFlow {
    query: QueryStep<GetObjectInput, GetObjectOperation>,
    complete: ReturnRecords,
}

impl GetObjectFlow {
    fn new(operation: GetObjectOperation) -> Result<Self, ValidationError> {
        let complete = ReturnRecords;
        let config = QueryStepConfig::new(
            "GetObject",
            StepAnnotations::new(
                "pipedrive-records",
                "Pipedrive records",
                "Read the full Pipedrive record for the selected ID.",
            ),
            operation,
            ConnectionRef::new("pipedrive", CONNECTION_NAME),
            |input: &GetObjectInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_object_step(config)?,
            complete,
        })
    }
}

impl Flow for GetObjectFlow {
    type StartInput = GetObjectInput;

    fn flow_type(&self) -> &'static str {
        "RustPipedriveGetObject"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetObjectFlow::new(client.get_object())?)
}

#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProvider::new("getObject-success")?;
    let client = fixture.client()?;
    let result: CRMObject =
        support::read_once(|| GetObjectFlow::new(client.get_object()), fixture.input())?;
    fixture.verify(result);
    Ok(())
}
