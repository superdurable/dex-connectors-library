// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_pipedrive::{
    CRMObject, Client, UpdateObjectInput, UpdateObjectOperation, new_update_object_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::{collections::BTreeMap, error::Error, sync::Arc};

const CONNECTION_NAME: &str = "pipedrive";

// dex:group group-id:pipedrive-records group-label:"Pipedrive records"
// dex:explanation text:"Return the record data provided by the Pipedrive update."
struct ReturnRecords;

impl Step for ReturnRecords {
    type Input = MutationResult<Option<CRMObject>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdateObjectFlow {
    update: MutationStep<UpdateObjectInput, UpdateObjectOperation>,
    complete: ReturnRecords,
}

impl UpdateObjectFlow {
    fn new(operation: UpdateObjectOperation) -> Result<Self, ValidationError> {
        let complete = ReturnRecords;
        let config = MutationStepConfig::new(
            "UpdateObject",
            StepAnnotations::new(
                "pipedrive-records",
                "Pipedrive records",
                "Set only the named standard and custom fields on the selected record.",
            ),
            operation,
            ConnectionRef::new("pipedrive", CONNECTION_NAME),
            |input: &UpdateObjectInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            update: new_update_object_step(config)?,
            complete,
        })
    }
}

impl Flow for UpdateObjectFlow {
    type StartInput = UpdateObjectInput;

    fn flow_type(&self) -> &'static str {
        "RustPipedriveUpdateObject"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.update).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdateObjectFlow::new(client.update_object())?)
}

#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProvider::new("updateObject-success")?;
    let client = fixture.client()?;
    let result: CRMObject = support::read_once(
        || UpdateObjectFlow::new(client.update_object()),
        fixture.input(),
    )?;
    fixture.verify(result);
    Ok(())
}
