// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    AutomationReference, Client, UpdateAutomationInput, UpdateAutomationOperation,
    new_update_automation_step,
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

// dex:group group-id:update-automation group-label:"Update automation"
// dex:explanation text:"Return the AutomationReference result."
struct ReturnAutomationReference;

impl Step for ReturnAutomationReference {
    type Input = MutationResult<Option<AutomationReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdateAutomationFlow {
    action: MutationStep<UpdateAutomationInput, UpdateAutomationOperation>,
    complete: ReturnAutomationReference,
}

impl UpdateAutomationFlow {
    fn new(operation: UpdateAutomationOperation) -> Result<Self, ValidationError> {
        let complete = ReturnAutomationReference;
        let config = MutationStepConfig::new(
            "UpdateAutomation",
            StepAnnotations::new(
                "update-automation",
                "Update automation",
                "Update automation in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &UpdateAutomationInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_update_automation_step(config)?,
            complete,
        })
    }
}

impl Flow for UpdateAutomationFlow {
    type StartInput = UpdateAutomationInput;

    fn flow_type(&self) -> &'static str {
        "RustResendUpdateAutomation"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdateAutomationFlow::new(client.update_automation())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, AutomationReference>("updateAutomation", |client| {
        UpdateAutomationFlow::new(client.update_automation())
    })
}
