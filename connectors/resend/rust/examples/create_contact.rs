// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, ContactReference, CreateContactInput, CreateContactOperation, new_create_contact_step,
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

// dex:group group-id:create-contact group-label:"Create contact"
// dex:explanation text:"Return the ContactReference result."
struct ReturnContactReference;

impl Step for ReturnContactReference {
    type Input = MutationResult<Option<ContactReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CreateContactFlow {
    action: MutationStep<CreateContactInput, CreateContactOperation>,
    complete: ReturnContactReference,
}

impl CreateContactFlow {
    fn new(operation: CreateContactOperation) -> Result<Self, ValidationError> {
        let complete = ReturnContactReference;
        let config = MutationStepConfig::new(
            "CreateContact",
            StepAnnotations::new(
                "create-contact",
                "Create contact",
                "Create contact in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &CreateContactInput| input.clone(),
            BTreeMap::from([("created".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_create_contact_step(config)?,
            complete,
        })
    }
}

impl Flow for CreateContactFlow {
    type StartInput = CreateContactInput;

    fn flow_type(&self) -> &'static str {
        "RustResendCreateContact"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreateContactFlow::new(client.create_contact())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, ContactReference>("createContact", |client| {
        CreateContactFlow::new(client.create_contact())
    })
}
