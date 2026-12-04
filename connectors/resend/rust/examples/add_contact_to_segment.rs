// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    AddContactToSegmentOperation, Client, ContactSegmentInput, ContactSegmentReference,
    new_add_contact_to_segment_step,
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

// dex:group group-id:add-contact-to-segment group-label:"Add contact to segment"
// dex:explanation text:"Return the ContactSegmentReference result."
struct ReturnContactSegmentReference;

impl Step for ReturnContactSegmentReference {
    type Input = MutationResult<Option<ContactSegmentReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct AddContactToSegmentFlow {
    action: MutationStep<ContactSegmentInput, AddContactToSegmentOperation>,
    complete: ReturnContactSegmentReference,
}

impl AddContactToSegmentFlow {
    fn new(operation: AddContactToSegmentOperation) -> Result<Self, ValidationError> {
        let complete = ReturnContactSegmentReference;
        let config = MutationStepConfig::new(
            "AddContactToSegment",
            StepAnnotations::new(
                "add-contact-to-segment",
                "Add contact to segment",
                "Add contact to segment from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ContactSegmentInput| input.clone(),
            BTreeMap::from([("added".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_add_contact_to_segment_step(config)?,
            complete,
        })
    }
}

impl Flow for AddContactToSegmentFlow {
    type StartInput = ContactSegmentInput;

    fn flow_type(&self) -> &'static str {
        "RustResendAddContactToSegment"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(AddContactToSegmentFlow::new(
        client.add_contact_to_segment(),
    )?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, ContactSegmentReference>("addContactToSegment", |client| {
        AddContactToSegmentFlow::new(client.add_contact_to_segment())
    })
}
