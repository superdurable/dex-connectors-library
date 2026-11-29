// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, DeleteSegmentInput, DeleteSegmentOperation, DeletedSegment, new_delete_segment_step,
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

// dex:group group-id:delete-segment group-label:"Delete segment"
// dex:explanation text:"Return the DeletedSegment result."
struct ReturnDeletedSegment;

impl Step for ReturnDeletedSegment {
    type Input = MutationResult<Option<DeletedSegment>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct DeleteSegmentFlow {
    deletion: MutationStep<DeleteSegmentInput, DeleteSegmentOperation>,
    complete: ReturnDeletedSegment,
}

impl DeleteSegmentFlow {
    fn new(operation: DeleteSegmentOperation) -> Result<Self, ValidationError> {
        let complete = ReturnDeletedSegment;
        let config = MutationStepConfig::new(
            "DeleteSegment",
            StepAnnotations::new(
                "delete-segment",
                "Delete segment",
                "Delete segment from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &DeleteSegmentInput| input.clone(),
            BTreeMap::from([("deleted".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            deletion: new_delete_segment_step(config)?,
            complete,
        })
    }
}

impl Flow for DeleteSegmentFlow {
    type StartInput = DeleteSegmentInput;

    fn flow_type(&self) -> &'static str {
        "RustResendDeleteSegment"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.deletion).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DeleteSegmentFlow::new(client.delete_segment())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, DeletedSegment>("deleteSegment", |client| {
        DeleteSegmentFlow::new(client.delete_segment())
    })
}
