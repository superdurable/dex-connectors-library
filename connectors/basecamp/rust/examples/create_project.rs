// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_basecamp::{
    CreateProjectInput, CreateProjectOperation, Project, ResourceActions, new_create_project_step,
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

struct CreateProjectFlow {
    action: MutationStep<CreateProjectInput, CreateProjectOperation>,
    complete: ReturnProject,
}

impl CreateProjectFlow {
    fn new(operation: CreateProjectOperation) -> Result<Self, ValidationError> {
        let complete = ReturnProject;
        let config = MutationStepConfig::new(
            "CreateProject",
            StepAnnotations::new(
                "basecamp-resources",
                "Basecamp resources",
                "Create a Basecamp project with a name and optional description.",
            ),
            operation,
            ConnectionRef::new("basecamp", CONNECTION_NAME),
            |input: &CreateProjectInput| input.clone(),
            BTreeMap::from([("created".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_create_project_step(config)?,
            complete,
        })
    }
}

impl Flow for CreateProjectFlow {
    type StartInput = CreateProjectInput;

    fn flow_type(&self) -> &'static str {
        "RustBasecampCreateProject"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let actions = ResourceActions::from_project(&project, CONNECTION_NAME)?;
    support::serve(CreateProjectFlow::new(actions.create_project())?)
}

#[test]
fn apply_resource_change_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::with_creation_failures(
        "createProject-success",
        4,
        false,
    )?;
    let actions = provider.actions()?;
    let result: Project = support::run_flow(
        || CreateProjectFlow::new(actions.create_project()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 5);
    let ambiguous = support::fixture::RecordedProvider::with_creation_failures(
        "createProject-success",
        0,
        true,
    )?;
    let actions = ambiguous.actions()?;
    let result = support::run_flow_result(
        || CreateProjectFlow::new(actions.create_project()),
        serde_json::from_value(ambiguous.scenario["input"].clone())?,
    )?;
    assert_eq!(
        result.status(),
        dex_connectors_sdk::dex_sdk::FlowStatus::Failed
    );
    assert!(
        result
            .error_message()
            .unwrap_or_default()
            .contains("uncertain"),
        "{:?}",
        result.error_message()
    );
    assert_eq!(ambiguous.calls.load(std::sync::atomic::Ordering::SeqCst), 3);
    Ok(())
}
