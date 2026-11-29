// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, GetSegmentInput, GetSegmentOperation, Segment, new_get_segment_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "resend";

// dex:group group-id:get-segment group-label:"Read segment"
// dex:explanation text:"Return the Segment result."
struct ReturnSegment;

impl Step for ReturnSegment {
    type Input = QueryResult<Option<Segment>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetSegmentFlow {
    query: QueryStep<GetSegmentInput, GetSegmentOperation>,
    complete: ReturnSegment,
}

impl GetSegmentFlow {
    fn new(operation: GetSegmentOperation) -> Result<Self, ValidationError> {
        let complete = ReturnSegment;
        let config = QueryStepConfig::new(
            "GetSegment",
            StepAnnotations::new(
                "get-segment",
                "Read segment",
                "Read one segment from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &GetSegmentInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_segment_step(config)?,
            complete,
        })
    }
}

impl Flow for GetSegmentFlow {
    type StartInput = GetSegmentInput;

    fn flow_type(&self) -> &'static str {
        "RustResendGetSegment"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetSegmentFlow::new(client.get_segment())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, Segment>("getSegment", |client| {
        GetSegmentFlow::new(client.get_segment())
    })
}
