// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    AutomationReference, Client, DuplicateAutomationInput, DuplicateAutomationOperation,
    new_duplicate_automation_step,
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

// dex:group group-id:duplicate-automation group-label:"Duplicate automation"
// dex:explanation text:"Return the AutomationReference result."
struct ReturnAutomationReference;

impl Step for ReturnAutomationReference {
    type Input = MutationResult<Option<AutomationReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct DuplicateAutomationFlow {
    action: MutationStep<DuplicateAutomationInput, DuplicateAutomationOperation>,
    complete: ReturnAutomationReference,
}

impl DuplicateAutomationFlow {
    fn new(operation: DuplicateAutomationOperation) -> Result<Self, ValidationError> {
        let complete = ReturnAutomationReference;
        let config = MutationStepConfig::new(
            "DuplicateAutomation",
            StepAnnotations::new(
                "duplicate-automation",
                "Duplicate automation",
                "Duplicate automation in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &DuplicateAutomationInput| input.clone(),
            BTreeMap::from([("duplicated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_duplicate_automation_step(config)?,
            complete,
        })
    }
}

impl Flow for DuplicateAutomationFlow {
    type StartInput = DuplicateAutomationInput;

    fn flow_type(&self) -> &'static str {
        "RustResendDuplicateAutomation"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DuplicateAutomationFlow::new(client.duplicate_automation())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, AutomationReference>("duplicateAutomation", |client| {
        DuplicateAutomationFlow::new(client.duplicate_automation())
    })
}
