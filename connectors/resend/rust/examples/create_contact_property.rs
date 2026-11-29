// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, ContactPropertyReference, CreateContactPropertyInput, CreateContactPropertyOperation,
    new_create_contact_property_step,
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

// dex:group group-id:create-contact-property group-label:"Create contact property"
// dex:explanation text:"Return the ContactPropertyReference result."
struct ReturnContactPropertyReference;

impl Step for ReturnContactPropertyReference {
    type Input = MutationResult<Option<ContactPropertyReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CreateContactPropertyFlow {
    action: MutationStep<CreateContactPropertyInput, CreateContactPropertyOperation>,
    complete: ReturnContactPropertyReference,
}

impl CreateContactPropertyFlow {
    fn new(operation: CreateContactPropertyOperation) -> Result<Self, ValidationError> {
        let complete = ReturnContactPropertyReference;
        let config = MutationStepConfig::new(
            "CreateContactProperty",
            StepAnnotations::new(
                "create-contact-property",
                "Create contact property",
                "Create contact property in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &CreateContactPropertyInput| input.clone(),
            BTreeMap::from([("created".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_create_contact_property_step(config)?,
            complete,
        })
    }
}

impl Flow for CreateContactPropertyFlow {
    type StartInput = CreateContactPropertyInput;

    fn flow_type(&self) -> &'static str {
        "RustResendCreateContactProperty"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreateContactPropertyFlow::new(
        client.create_contact_property(),
    )?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, ContactPropertyReference>(
        "createContactProperty",
        |client| CreateContactPropertyFlow::new(client.create_contact_property()),
    )
}
