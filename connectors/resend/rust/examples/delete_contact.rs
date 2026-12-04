// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, DeleteContactInput, DeleteContactOperation, DeletedContact, new_delete_contact_step,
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

// dex:group group-id:delete-contact group-label:"Delete contact"
// dex:explanation text:"Return the DeletedContact result."
struct ReturnDeletedContact;

impl Step for ReturnDeletedContact {
    type Input = MutationResult<Option<DeletedContact>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct DeleteContactFlow {
    deletion: MutationStep<DeleteContactInput, DeleteContactOperation>,
    complete: ReturnDeletedContact,
}

impl DeleteContactFlow {
    fn new(operation: DeleteContactOperation) -> Result<Self, ValidationError> {
        let complete = ReturnDeletedContact;
        let config = MutationStepConfig::new(
            "DeleteContact",
            StepAnnotations::new(
                "delete-contact",
                "Delete contact",
                "Delete contact from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &DeleteContactInput| input.clone(),
            BTreeMap::from([("deleted".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            deletion: new_delete_contact_step(config)?,
            complete,
        })
    }
}

impl Flow for DeleteContactFlow {
    type StartInput = DeleteContactInput;

    fn flow_type(&self) -> &'static str {
        "RustResendDeleteContact"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.deletion).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DeleteContactFlow::new(client.delete_contact())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, DeletedContact>("deleteContact", |client| {
        DeleteContactFlow::new(client.delete_contact())
    })
}
