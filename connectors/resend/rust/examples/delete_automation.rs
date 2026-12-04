// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, DeleteAutomationInput, DeleteAutomationOperation, DeletedAutomation,
    new_delete_automation_step,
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

// dex:group group-id:delete-automation group-label:"Delete automation"
// dex:explanation text:"Return the DeletedAutomation result."
struct ReturnDeletedAutomation;

impl Step for ReturnDeletedAutomation {
    type Input = MutationResult<Option<DeletedAutomation>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct DeleteAutomationFlow {
    deletion: MutationStep<DeleteAutomationInput, DeleteAutomationOperation>,
    complete: ReturnDeletedAutomation,
}

impl DeleteAutomationFlow {
    fn new(operation: DeleteAutomationOperation) -> Result<Self, ValidationError> {
        let complete = ReturnDeletedAutomation;
        let config = MutationStepConfig::new(
            "DeleteAutomation",
            StepAnnotations::new(
                "delete-automation",
                "Delete automation",
                "Delete automation from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &DeleteAutomationInput| input.clone(),
            BTreeMap::from([("deleted".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            deletion: new_delete_automation_step(config)?,
            complete,
        })
    }
}

impl Flow for DeleteAutomationFlow {
    type StartInput = DeleteAutomationInput;

    fn flow_type(&self) -> &'static str {
        "RustResendDeleteAutomation"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.deletion).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DeleteAutomationFlow::new(client.delete_automation())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, DeletedAutomation>("deleteAutomation", |client| {
        DeleteAutomationFlow::new(client.delete_automation())
    })
}
