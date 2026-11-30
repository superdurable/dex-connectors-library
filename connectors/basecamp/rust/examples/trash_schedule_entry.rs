// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_basecamp::{
    GetScheduleEntryInput, ResourceActions, ScheduleEntryActionResult, TrashScheduleEntryOperation,
    new_trash_schedule_entry_step,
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
struct ReturnScheduleEntryActionResult;

impl Step for ReturnScheduleEntryActionResult {
    type Input = MutationResult<Option<ScheduleEntryActionResult>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct TrashScheduleEntryFlow {
    action: MutationStep<GetScheduleEntryInput, TrashScheduleEntryOperation>,
    complete: ReturnScheduleEntryActionResult,
}

impl TrashScheduleEntryFlow {
    fn new(operation: TrashScheduleEntryOperation) -> Result<Self, ValidationError> {
        let complete = ReturnScheduleEntryActionResult;
        let config = MutationStepConfig::new(
            "TrashScheduleEntry",
            StepAnnotations::new(
                "basecamp-resources",
                "Basecamp resources",
                "Trash a schedule entry recording.",
            ),
            operation,
            ConnectionRef::new("basecamp", CONNECTION_NAME),
            |input: &GetScheduleEntryInput| input.clone(),
            BTreeMap::from([("trashed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_trash_schedule_entry_step(config)?,
            complete,
        })
    }
}

impl Flow for TrashScheduleEntryFlow {
    type StartInput = GetScheduleEntryInput;

    fn flow_type(&self) -> &'static str {
        "RustBasecampTrashScheduleEntry"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let actions = ResourceActions::from_project(&project, CONNECTION_NAME)?;
    support::serve(TrashScheduleEntryFlow::new(actions.trash_schedule_entry())?)
}

#[test]
fn apply_resource_change_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("trashScheduleEntry-success")?;
    let actions = provider.actions()?;
    let result: ScheduleEntryActionResult = support::run_flow(
        || TrashScheduleEntryFlow::new(actions.trash_schedule_entry()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
