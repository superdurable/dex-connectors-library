// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_basecamp::{
    GetProjectInput, ProjectActionResult, ResourceActions, TrashProjectOperation,
    new_trash_project_step,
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
struct ReturnProjectActionResult;

impl Step for ReturnProjectActionResult {
    type Input = MutationResult<Option<ProjectActionResult>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct TrashProjectFlow {
    action: MutationStep<GetProjectInput, TrashProjectOperation>,
    complete: ReturnProjectActionResult,
}

impl TrashProjectFlow {
    fn new(operation: TrashProjectOperation) -> Result<Self, ValidationError> {
        let complete = ReturnProjectActionResult;
        let config = MutationStepConfig::new(
            "TrashProject",
            StepAnnotations::new(
                "basecamp-resources",
                "Basecamp resources",
                "Trash a Basecamp project.",
            ),
            operation,
            ConnectionRef::new("basecamp", CONNECTION_NAME),
            |input: &GetProjectInput| input.clone(),
            BTreeMap::from([("trashed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_trash_project_step(config)?,
            complete,
        })
    }
}

impl Flow for TrashProjectFlow {
    type StartInput = GetProjectInput;

    fn flow_type(&self) -> &'static str {
        "RustBasecampTrashProject"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let actions = ResourceActions::from_project(&project, CONNECTION_NAME)?;
    support::serve(TrashProjectFlow::new(actions.trash_project())?)
}

#[test]
fn apply_resource_change_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("trashProject-success")?;
    let actions = provider.actions()?;
    let result: ProjectActionResult = support::run_flow(
        || TrashProjectFlow::new(actions.trash_project()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
