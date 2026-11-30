// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_basecamp::{
    Project, ResourceActions, UpdateProjectInput, UpdateProjectOperation, new_update_project_step,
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
struct ReturnProject;

impl Step for ReturnProject {
    type Input = MutationResult<Option<Project>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdateProjectFlow {
    action: MutationStep<UpdateProjectInput, UpdateProjectOperation>,
    complete: ReturnProject,
}

impl UpdateProjectFlow {
    fn new(operation: UpdateProjectOperation) -> Result<Self, ValidationError> {
        let complete = ReturnProject;
        let config = MutationStepConfig::new(
            "UpdateProject",
            StepAnnotations::new(
                "basecamp-resources",
                "Basecamp resources",
                "Replace a project's name and description.",
            ),
            operation,
            ConnectionRef::new("basecamp", CONNECTION_NAME),
            |input: &UpdateProjectInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_update_project_step(config)?,
            complete,
        })
    }
}

impl Flow for UpdateProjectFlow {
    type StartInput = UpdateProjectInput;

    fn flow_type(&self) -> &'static str {
        "RustBasecampUpdateProject"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let actions = ResourceActions::from_project(&project, CONNECTION_NAME)?;
    support::serve(UpdateProjectFlow::new(actions.update_project())?)
}

#[test]
fn apply_resource_change_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("updateProject-success")?;
    let actions = provider.actions()?;
    let result: Project = support::run_flow(
        || UpdateProjectFlow::new(actions.update_project()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
