// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, SegmentReference, UpdateSegmentInput, UpdateSegmentOperation, new_update_segment_step,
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

// dex:group group-id:update-segment group-label:"Update segment"
// dex:explanation text:"Return the SegmentReference result."
struct ReturnSegmentReference;

impl Step for ReturnSegmentReference {
    type Input = MutationResult<Option<SegmentReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdateSegmentFlow {
    action: MutationStep<UpdateSegmentInput, UpdateSegmentOperation>,
    complete: ReturnSegmentReference,
}

impl UpdateSegmentFlow {
    fn new(operation: UpdateSegmentOperation) -> Result<Self, ValidationError> {
        let complete = ReturnSegmentReference;
        let config = MutationStepConfig::new(
            "UpdateSegment",
            StepAnnotations::new(
                "update-segment",
                "Update segment",
                "Update segment in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &UpdateSegmentInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_update_segment_step(config)?,
            complete,
        })
    }
}

impl Flow for UpdateSegmentFlow {
    type StartInput = UpdateSegmentInput;

    fn flow_type(&self) -> &'static str {
        "RustResendUpdateSegment"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdateSegmentFlow::new(client.update_segment())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, SegmentReference>("updateSegment", |client| {
        UpdateSegmentFlow::new(client.update_segment())
    })
}
