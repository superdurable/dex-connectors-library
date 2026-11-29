// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_harvest::{
    Client, CreateTimeEntryByDurationInput, HarvestCreation, TimeEntry,
    new_create_time_entry_by_duration_step,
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

struct CreateTimeEntryByDurationFlow {
    create: MutationStep<
        CreateTimeEntryByDurationInput,
        HarvestCreation<CreateTimeEntryByDurationInput, TimeEntry>,
    >,
    complete: ReturnCreatedRecord,
}

impl CreateTimeEntryByDurationFlow {
    fn new(
        operation: HarvestCreation<CreateTimeEntryByDurationInput, TimeEntry>,
    ) -> Result<Self, ValidationError> {
        let complete = ReturnCreatedRecord;
        let config = MutationStepConfig::new(
            "CreateTimeEntryByDuration",
            StepAnnotations::new(
                "harvest-create",
                "Harvest create",
                "Create a Harvest time entry by duration.",
            ),
            operation,
            ConnectionRef::new("harvest", CONNECTION_NAME),
            |input: &CreateTimeEntryByDurationInput| input.clone(),
            BTreeMap::from([("created".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            create: new_create_time_entry_by_duration_step(config)?,
            complete,
        })
    }
}

impl Flow for CreateTimeEntryByDurationFlow {
    type StartInput = CreateTimeEntryByDurationInput;

    fn flow_type(&self) -> &'static str {
        "RustHarvestCreateTimeEntryByDuration"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.create).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreateTimeEntryByDurationFlow::new(
        client.create_time_entry_by_duration(),
    )?)
}

#[test]
fn retries_and_returns_the_recorded_result() -> Result<(), Box<dyn Error>> {
    support::fixture::verify::<_, TimeEntry>("createTimeEntryByDuration", |client| {
        CreateTimeEntryByDurationFlow::new(client.create_time_entry_by_duration())
    })
}
