// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_harvest::{
    Client, HarvestUpdate, TimeEntry, UpdateTimeEntryInput, new_update_time_entry_step,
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

// dex:group group-id:harvest-update group-label:"Harvest update"
// dex:explanation text:"Return the updated Harvest record."
struct ReturnUpdatedRecord;

impl Step for ReturnUpdatedRecord {
    type Input = MutationResult<Option<TimeEntry>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdateTimeEntryFlow {
    update: MutationStep<UpdateTimeEntryInput, HarvestUpdate<UpdateTimeEntryInput, TimeEntry>>,
    complete: ReturnUpdatedRecord,
}

impl UpdateTimeEntryFlow {
    fn new(
        operation: HarvestUpdate<UpdateTimeEntryInput, TimeEntry>,
    ) -> Result<Self, ValidationError> {
        let complete = ReturnUpdatedRecord;
        let config = MutationStepConfig::new(
            "UpdateTimeEntry",
            StepAnnotations::new(
                "harvest-update",
                "Harvest update",
                "Update the selected Harvest time entry.",
            ),
            operation,
            ConnectionRef::new("harvest", CONNECTION_NAME),
            |input: &UpdateTimeEntryInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            update: new_update_time_entry_step(config)?,
            complete,
        })
    }
}

impl Flow for UpdateTimeEntryFlow {
    type StartInput = UpdateTimeEntryInput;

    fn flow_type(&self) -> &'static str {
        "RustHarvestUpdateTimeEntry"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.update).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdateTimeEntryFlow::new(client.update_time_entry())?)
}

#[test]
fn retries_and_returns_the_recorded_result() -> Result<(), Box<dyn Error>> {
    support::fixture::verify::<_, TimeEntry>("updateTimeEntry", |client| {
        UpdateTimeEntryFlow::new(client.update_time_entry())
    })
}
