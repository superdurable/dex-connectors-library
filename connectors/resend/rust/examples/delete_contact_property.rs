// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, DeleteContactPropertyInput, DeleteContactPropertyOperation, DeletedContactProperty,
    new_delete_contact_property_step,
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

// dex:group group-id:delete-contact-property group-label:"Delete contact property"
// dex:explanation text:"Return the DeletedContactProperty result."
struct ReturnDeletedContactProperty;

impl Step for ReturnDeletedContactProperty {
    type Input = MutationResult<Option<DeletedContactProperty>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct DeleteContactPropertyFlow {
    deletion: MutationStep<DeleteContactPropertyInput, DeleteContactPropertyOperation>,
    complete: ReturnDeletedContactProperty,
}

impl DeleteContactPropertyFlow {
    fn new(operation: DeleteContactPropertyOperation) -> Result<Self, ValidationError> {
        let complete = ReturnDeletedContactProperty;
        let config = MutationStepConfig::new(
            "DeleteContactProperty",
            StepAnnotations::new(
                "delete-contact-property",
                "Delete contact property",
                "Delete contact property from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &DeleteContactPropertyInput| input.clone(),
            BTreeMap::from([("deleted".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            deletion: new_delete_contact_property_step(config)?,
            complete,
        })
    }
}

impl Flow for DeleteContactPropertyFlow {
    type StartInput = DeleteContactPropertyInput;

    fn flow_type(&self) -> &'static str {
        "RustResendDeleteContactProperty"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.deletion).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DeleteContactPropertyFlow::new(
        client.delete_contact_property(),
    )?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, DeletedContactProperty>("deleteContactProperty", |client| {
        DeleteContactPropertyFlow::new(client.delete_contact_property())
    })
}
