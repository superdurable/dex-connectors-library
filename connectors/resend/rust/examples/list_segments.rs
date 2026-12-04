// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, ListSegmentsInput, ListSegmentsOperation, SegmentPage, new_list_segments_step,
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

// dex:group group-id:list-segments group-label:"List segments"
// dex:explanation text:"Return the SegmentPage result."
struct ReturnSegmentPage;

impl Step for ReturnSegmentPage {
    type Input = QueryResult<Option<SegmentPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListSegmentsFlow {
    query: QueryStep<ListSegmentsInput, ListSegmentsOperation>,
    complete: ReturnSegmentPage,
}

impl ListSegmentsFlow {
    fn new(operation: ListSegmentsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnSegmentPage;
        let config = QueryStepConfig::new(
            "ListSegments",
            StepAnnotations::new(
                "list-segments",
                "List segments",
                "List segments from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ListSegmentsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_segments_step(config)?,
            complete,
        })
    }
}

impl Flow for ListSegmentsFlow {
    type StartInput = ListSegmentsInput;

    fn flow_type(&self) -> &'static str {
        "RustResendListSegments"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListSegmentsFlow::new(client.list_segments())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, SegmentPage>("listSegments", |client| {
        ListSegmentsFlow::new(client.list_segments())
    })
}
