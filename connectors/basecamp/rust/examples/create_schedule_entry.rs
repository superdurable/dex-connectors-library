// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_basecamp::{
    CreateScheduleEntryInput, CreateScheduleEntryOperation, ResourceActions, ScheduleEntry,
    new_create_schedule_entry_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::{collections::BTreeMap, error::Error};

const CONNECTION_NAME: &str = "basecamp";

// dex:group group-id:basecamp-resources group-label:"Basecamp resources"
// dex:explanation text:"Return the acknowledged change to the caller."
struct ReturnScheduleEntry;

impl Step for ReturnScheduleEntry {
    type Input = MutationResult<Option<ScheduleEntry>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CreateScheduleEntryFlow {
    action: MutationStep<CreateScheduleEntryInput, CreateScheduleEntryOperation>,
    complete: ReturnScheduleEntry,
}

impl CreateScheduleEntryFlow {
    fn new(operation: CreateScheduleEntryOperation) -> Result<Self, ValidationError> {
        let complete = ReturnScheduleEntry;
        let config = MutationStepConfig::new(
            "CreateScheduleEntry",
            StepAnnotations::new(
                "basecamp-resources",
                "Basecamp resources",
                "Create a dated schedule entry.",
            ),
            operation,
            ConnectionRef::new("basecamp", CONNECTION_NAME),
            |input: &CreateScheduleEntryInput| input.clone(),
            BTreeMap::from([("created".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_create_schedule_entry_step(config)?,
            complete,
        })
    }
}

impl Flow for CreateScheduleEntryFlow {
    type StartInput = CreateScheduleEntryInput;

    fn flow_type(&self) -> &'static str {
        "RustBasecampCreateScheduleEntry"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let actions = ResourceActions::from_project(&project, CONNECTION_NAME)?;
    support::serve(CreateScheduleEntryFlow::new(
        actions.create_schedule_entry(),
    )?)
}

#[test]
fn apply_resource_change_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("createScheduleEntry-success")?;
    let actions = provider.actions()?;
    let result: ScheduleEntry = support::run_flow(
        || CreateScheduleEntryFlow::new(actions.create_schedule_entry()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
