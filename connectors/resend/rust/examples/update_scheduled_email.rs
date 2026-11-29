// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, EmailReference, UpdateScheduledEmailInput, UpdateScheduledEmailOperation,
    new_update_scheduled_email_step,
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

// dex:group group-id:update-scheduled-email group-label:"Update scheduled email"
// dex:explanation text:"Return the EmailReference result."
struct ReturnEmailReference;

impl Step for ReturnEmailReference {
    type Input = MutationResult<Option<EmailReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdateScheduledEmailFlow {
    action: MutationStep<UpdateScheduledEmailInput, UpdateScheduledEmailOperation>,
    complete: ReturnEmailReference,
}

impl UpdateScheduledEmailFlow {
    fn new(operation: UpdateScheduledEmailOperation) -> Result<Self, ValidationError> {
        let complete = ReturnEmailReference;
        let config = MutationStepConfig::new(
            "UpdateScheduledEmail",
            StepAnnotations::new(
                "update-scheduled-email",
                "Update scheduled email",
                "Update scheduled email in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &UpdateScheduledEmailInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_update_scheduled_email_step(config)?,
            complete,
        })
    }
}

impl Flow for UpdateScheduledEmailFlow {
    type StartInput = UpdateScheduledEmailInput;

    fn flow_type(&self) -> &'static str {
        "RustResendUpdateScheduledEmail"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdateScheduledEmailFlow::new(
        client.update_scheduled_email(),
    )?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, EmailReference>("updateScheduledEmail", |client| {
        UpdateScheduledEmailFlow::new(client.update_scheduled_email())
    })
}
