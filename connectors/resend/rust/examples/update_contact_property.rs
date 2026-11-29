// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, ContactPropertyReference, UpdateContactPropertyInput, UpdateContactPropertyOperation,
    new_update_contact_property_step,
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

// dex:group group-id:update-contact-property group-label:"Update contact property"
// dex:explanation text:"Return the ContactPropertyReference result."
struct ReturnContactPropertyReference;

impl Step for ReturnContactPropertyReference {
    type Input = MutationResult<Option<ContactPropertyReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdateContactPropertyFlow {
    action: MutationStep<UpdateContactPropertyInput, UpdateContactPropertyOperation>,
    complete: ReturnContactPropertyReference,
}

impl UpdateContactPropertyFlow {
    fn new(operation: UpdateContactPropertyOperation) -> Result<Self, ValidationError> {
        let complete = ReturnContactPropertyReference;
        let config = MutationStepConfig::new(
            "UpdateContactProperty",
            StepAnnotations::new(
                "update-contact-property",
                "Update contact property",
                "Update contact property in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &UpdateContactPropertyInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_update_contact_property_step(config)?,
            complete,
        })
    }
}

impl Flow for UpdateContactPropertyFlow {
    type StartInput = UpdateContactPropertyInput;

    fn flow_type(&self) -> &'static str {
        "RustResendUpdateContactProperty"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdateContactPropertyFlow::new(
        client.update_contact_property(),
    )?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, ContactPropertyReference>(
        "updateContactProperty",
        |client| UpdateContactPropertyFlow::new(client.update_contact_property()),
    )
}
