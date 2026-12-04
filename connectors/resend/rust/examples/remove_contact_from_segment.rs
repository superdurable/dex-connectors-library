// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, ContactSegmentInput, RemoveContactFromSegmentOperation, RemovedContactSegment,
    new_remove_contact_from_segment_step,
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

// dex:group group-id:remove-contact-from-segment group-label:"Remove contact from segment"
// dex:explanation text:"Return the RemovedContactSegment result."
struct ReturnRemovedContactSegment;

impl Step for ReturnRemovedContactSegment {
    type Input = MutationResult<Option<RemovedContactSegment>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct RemoveContactFromSegmentFlow {
    action: MutationStep<ContactSegmentInput, RemoveContactFromSegmentOperation>,
    complete: ReturnRemovedContactSegment,
}

impl RemoveContactFromSegmentFlow {
    fn new(operation: RemoveContactFromSegmentOperation) -> Result<Self, ValidationError> {
        let complete = ReturnRemovedContactSegment;
        let config = MutationStepConfig::new(
            "RemoveContactFromSegment",
            StepAnnotations::new(
                "remove-contact-from-segment",
                "Remove contact from segment",
                "Remove contact from segment from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ContactSegmentInput| input.clone(),
            BTreeMap::from([("removed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_remove_contact_from_segment_step(config)?,
            complete,
        })
    }
}

impl Flow for RemoveContactFromSegmentFlow {
    type StartInput = ContactSegmentInput;

    fn flow_type(&self) -> &'static str {
        "RustResendRemoveContactFromSegment"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(RemoveContactFromSegmentFlow::new(
        client.remove_contact_from_segment(),
    )?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, RemovedContactSegment>(
        "removeContactFromSegment",
        |client| RemoveContactFromSegmentFlow::new(client.remove_contact_from_segment()),
    )
}
