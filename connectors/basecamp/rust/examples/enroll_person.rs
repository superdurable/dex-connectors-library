// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_basecamp::{
    EnrollPersonInput, EnrollPersonOperation, EnrollmentResult, ResourceActions,
    new_enroll_person_step,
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
struct ReturnEnrollmentResult;

impl Step for ReturnEnrollmentResult {
    type Input = MutationResult<Option<EnrollmentResult>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct EnrollPersonFlow {
    action: MutationStep<EnrollPersonInput, EnrollPersonOperation>,
    complete: ReturnEnrollmentResult,
}

impl EnrollPersonFlow {
    fn new(operation: EnrollPersonOperation) -> Result<Self, ValidationError> {
        let complete = ReturnEnrollmentResult;
        let config = MutationStepConfig::new(
            "EnrollPerson",
            StepAnnotations::new(
                "basecamp-resources",
                "Basecamp resources",
                "Enroll or invite one person into an account.",
            ),
            operation,
            ConnectionRef::new("basecamp", CONNECTION_NAME),
            |input: &EnrollPersonInput| input.clone(),
            BTreeMap::from([("enrolled".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_enroll_person_step(config)?,
            complete,
        })
    }
}

impl Flow for EnrollPersonFlow {
    type StartInput = EnrollPersonInput;

    fn flow_type(&self) -> &'static str {
        "RustBasecampEnrollPerson"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let actions = ResourceActions::from_project(&project, CONNECTION_NAME)?;
    support::serve(EnrollPersonFlow::new(actions.enroll_person())?)
}

#[test]
fn apply_resource_change_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("enrollPerson-success")?;
    let actions = provider.actions()?;
    let result: EnrollmentResult = support::run_flow(
        || EnrollPersonFlow::new(actions.enroll_person()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
