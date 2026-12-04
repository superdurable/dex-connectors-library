// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, CreateSegmentInput, CreateSegmentOperation, SegmentReference, new_create_segment_step,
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

// dex:group group-id:create-segment group-label:"Create segment"
// dex:explanation text:"Return the SegmentReference result."
struct ReturnSegmentReference;

impl Step for ReturnSegmentReference {
    type Input = MutationResult<Option<SegmentReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CreateSegmentFlow {
    action: MutationStep<CreateSegmentInput, CreateSegmentOperation>,
    complete: ReturnSegmentReference,
}

impl CreateSegmentFlow {
    fn new(operation: CreateSegmentOperation) -> Result<Self, ValidationError> {
        let complete = ReturnSegmentReference;
        let config = MutationStepConfig::new(
            "CreateSegment",
            StepAnnotations::new(
                "create-segment",
                "Create segment",
                "Create segment in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &CreateSegmentInput| input.clone(),
            BTreeMap::from([("created".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_create_segment_step(config)?,
            complete,
        })
    }
}

impl Flow for CreateSegmentFlow {
    type StartInput = CreateSegmentInput;

    fn flow_type(&self) -> &'static str {
        "RustResendCreateSegment"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreateSegmentFlow::new(client.create_segment())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, SegmentReference>("createSegment", |client| {
        CreateSegmentFlow::new(client.create_segment())
    })
}
