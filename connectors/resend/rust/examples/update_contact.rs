// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, ContactReference, UpdateContactInput, UpdateContactOperation, new_update_contact_step,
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

// dex:group group-id:update-contact group-label:"Update contact"
// dex:explanation text:"Return the ContactReference result."
struct ReturnContactReference;

impl Step for ReturnContactReference {
    type Input = MutationResult<Option<ContactReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdateContactFlow {
    action: MutationStep<UpdateContactInput, UpdateContactOperation>,
    complete: ReturnContactReference,
}

impl UpdateContactFlow {
    fn new(operation: UpdateContactOperation) -> Result<Self, ValidationError> {
        let complete = ReturnContactReference;
        let config = MutationStepConfig::new(
            "UpdateContact",
            StepAnnotations::new(
                "update-contact",
                "Update contact",
                "Update contact in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &UpdateContactInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_update_contact_step(config)?,
            complete,
        })
    }
}

impl Flow for UpdateContactFlow {
    type StartInput = UpdateContactInput;

    fn flow_type(&self) -> &'static str {
        "RustResendUpdateContact"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdateContactFlow::new(client.update_contact())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, ContactReference>("updateContact", |client| {
        UpdateContactFlow::new(client.update_contact())
    })
}
