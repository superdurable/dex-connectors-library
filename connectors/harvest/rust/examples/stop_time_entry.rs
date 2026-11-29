// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_harvest::{
    Client, HarvestTimerStop, TimeEntry, TimeEntryActionInput, new_stop_time_entry_step,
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

// dex:group group-id:harvest-timer group-label:"Harvest timer"
// dex:explanation text:"Return the stopped Harvest time entry."
struct ReturnStoppedEntry;

impl Step for ReturnStoppedEntry {
    type Input = MutationResult<Option<TimeEntry>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct StopTimeEntryFlow {
    stop: MutationStep<TimeEntryActionInput, HarvestTimerStop>,
    complete: ReturnStoppedEntry,
}

impl StopTimeEntryFlow {
    fn new(operation: HarvestTimerStop) -> Result<Self, ValidationError> {
        let complete = ReturnStoppedEntry;
        let config = MutationStepConfig::new(
            "StopTimeEntry",
            StepAnnotations::new(
                "harvest-timer",
                "Harvest timer",
                "Stop the selected Harvest timer.",
            ),
            operation,
            ConnectionRef::new("harvest", CONNECTION_NAME),
            |input: &TimeEntryActionInput| input.clone(),
            BTreeMap::from([("stopped".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            stop: new_stop_time_entry_step(config)?,
            complete,
        })
    }
}

impl Flow for StopTimeEntryFlow {
    type StartInput = TimeEntryActionInput;

    fn flow_type(&self) -> &'static str {
        "RustHarvestStopTimeEntry"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.stop).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(StopTimeEntryFlow::new(client.stop_time_entry())?)
}

#[test]
fn retries_and_returns_the_recorded_result() -> Result<(), Box<dyn Error>> {
    support::fixture::verify::<_, TimeEntry>("stopTimeEntry", |client| {
        StopTimeEntryFlow::new(client.stop_time_entry())
    })?;
    support::fixture::verify_case::<_, TimeEntry>("stopTimeEntry-readback-running", |client| {
        StopTimeEntryFlow::new(client.stop_time_entry())
    })
}
