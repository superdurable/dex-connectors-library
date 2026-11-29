// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_harvest::{
    Client, CreateTimeEntryByStartEndInput, HarvestCreation, TimeEntry,
    new_create_time_entry_by_start_end_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "harvest";

// dex:group group-id:harvest-create group-label:"Harvest create"
// dex:explanation text:"Return the created Harvest record."
struct ReturnCreatedRecord;

impl Step for ReturnCreatedRecord {
    type Input = MutationResult<Option<TimeEntry>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CreateTimeEntryByStartEndFlow {
    create: MutationStep<
        CreateTimeEntryByStartEndInput,
        HarvestCreation<CreateTimeEntryByStartEndInput, TimeEntry>,
    >,
    complete: ReturnCreatedRecord,
}

impl CreateTimeEntryByStartEndFlow {
    fn new(
        operation: HarvestCreation<CreateTimeEntryByStartEndInput, TimeEntry>,
    ) -> Result<Self, ValidationError> {
        let complete = ReturnCreatedRecord;
        let config = MutationStepConfig::new(
            "CreateTimeEntryByStartEnd",
            StepAnnotations::new(
                "harvest-create",
                "Harvest create",
                "Create a Harvest time entry by start end.",
            ),
            operation,
            ConnectionRef::new("harvest", CONNECTION_NAME),
            |input: &CreateTimeEntryByStartEndInput| input.clone(),
            BTreeMap::from([("created".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            create: new_create_time_entry_by_start_end_step(config)?,
            complete,
        })
    }
}

impl Flow for CreateTimeEntryByStartEndFlow {
    type StartInput = CreateTimeEntryByStartEndInput;

    fn flow_type(&self) -> &'static str {
        "RustHarvestCreateTimeEntryByStartEnd"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.create).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreateTimeEntryByStartEndFlow::new(
        client.create_time_entry_by_start_end(),
    )?)
}

#[test]
fn retries_and_returns_the_recorded_result() -> Result<(), Box<dyn Error>> {
    support::fixture::verify::<_, TimeEntry>("createTimeEntryByStartEnd", |client| {
        CreateTimeEntryByStartEndFlow::new(client.create_time_entry_by_start_end())
    })
}
