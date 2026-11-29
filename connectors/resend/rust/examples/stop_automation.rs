// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    AutomationStatus, Client, StopAutomationInput, StopAutomationOperation,
    new_stop_automation_step,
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

// dex:group group-id:stop-automation group-label:"Stop automation"
// dex:explanation text:"Return the AutomationStatus result."
struct ReturnAutomationStatus;

impl Step for ReturnAutomationStatus {
    type Input = MutationResult<Option<AutomationStatus>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct StopAutomationFlow {
    action: MutationStep<StopAutomationInput, StopAutomationOperation>,
    complete: ReturnAutomationStatus,
}

impl StopAutomationFlow {
    fn new(operation: StopAutomationOperation) -> Result<Self, ValidationError> {
        let complete = ReturnAutomationStatus;
        let config = MutationStepConfig::new(
            "StopAutomation",
            StepAnnotations::new(
                "stop-automation",
                "Stop automation",
                "Stop automation from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &StopAutomationInput| input.clone(),
            BTreeMap::from([("stopped".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_stop_automation_step(config)?,
            complete,
        })
    }
}

impl Flow for StopAutomationFlow {
    type StartInput = StopAutomationInput;

    fn flow_type(&self) -> &'static str {
        "RustResendStopAutomation"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(StopAutomationFlow::new(client.stop_automation())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, AutomationStatus>("stopAutomation", |client| {
        StopAutomationFlow::new(client.stop_automation())
    })
}
