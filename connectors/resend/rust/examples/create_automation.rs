// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    AutomationReference, Client, CreateAutomationInput, CreateAutomationOperation,
    new_create_automation_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "resend";

// dex:group group-id:create-automation group-label:"Create automation"
// dex:explanation text:"Return the AutomationReference result."
struct ReturnAutomationReference;

impl Step for ReturnAutomationReference {
    type Input = MutationResult<Option<AutomationReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CreateAutomationFlow {
    action: MutationStep<CreateAutomationInput, CreateAutomationOperation>,
    complete: ReturnAutomationReference,
}

impl CreateAutomationFlow {
    fn new(operation: CreateAutomationOperation) -> Result<Self, ValidationError> {
        let complete = ReturnAutomationReference;
        let config = MutationStepConfig::new(
            "CreateAutomation",
            StepAnnotations::new(
                "create-automation",
                "Create automation",
                "Create automation in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &CreateAutomationInput| input.clone(),
            BTreeMap::from([("created".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_create_automation_step(config)?,
            complete,
        })
    }
}

impl Flow for CreateAutomationFlow {
    type StartInput = CreateAutomationInput;

    fn flow_type(&self) -> &'static str {
        "RustResendCreateAutomation"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreateAutomationFlow::new(client.create_automation())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, AutomationReference>("createAutomation", |client| {
        CreateAutomationFlow::new(client.create_automation())
    })
}
