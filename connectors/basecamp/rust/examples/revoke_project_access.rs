// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_basecamp::{
    ProjectPersonAccessInput, ProjectPersonAccessResult, ResourceActions,
    RevokeProjectAccessOperation, new_revoke_project_access_step,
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
struct ReturnProjectPersonAccessResult;

impl Step for ReturnProjectPersonAccessResult {
    type Input = MutationResult<Option<ProjectPersonAccessResult>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct RevokeProjectAccessFlow {
    action: MutationStep<ProjectPersonAccessInput, RevokeProjectAccessOperation>,
    complete: ReturnProjectPersonAccessResult,
}

impl RevokeProjectAccessFlow {
    fn new(operation: RevokeProjectAccessOperation) -> Result<Self, ValidationError> {
        let complete = ReturnProjectPersonAccessResult;
        let config = MutationStepConfig::new(
            "RevokeProjectAccess",
            StepAnnotations::new(
                "basecamp-resources",
                "Basecamp resources",
                "Revoke a person's project access.",
            ),
            operation,
            ConnectionRef::new("basecamp", CONNECTION_NAME),
            |input: &ProjectPersonAccessInput| input.clone(),
            BTreeMap::from([("revoked".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_revoke_project_access_step(config)?,
            complete,
        })
    }
}

impl Flow for RevokeProjectAccessFlow {
    type StartInput = ProjectPersonAccessInput;

    fn flow_type(&self) -> &'static str {
        "RustBasecampRevokeProjectAccess"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let actions = ResourceActions::from_project(&project, CONNECTION_NAME)?;
    support::serve(RevokeProjectAccessFlow::new(
        actions.revoke_project_access(),
    )?)
}

#[test]
fn apply_resource_change_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("revokeProjectAccess-success")?;
    let actions = provider.actions()?;
    let result: ProjectPersonAccessResult = support::run_flow(
        || RevokeProjectAccessFlow::new(actions.revoke_project_access()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
