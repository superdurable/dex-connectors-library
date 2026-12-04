// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, ListContactSegmentsInput, ListContactSegmentsOperation, SegmentPage,
    new_list_contact_segments_step,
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

// dex:group group-id:list-contact-segments group-label:"List contact segments"
// dex:explanation text:"Return the SegmentPage result."
struct ReturnSegmentPage;

impl Step for ReturnSegmentPage {
    type Input = QueryResult<Option<SegmentPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListContactSegmentsFlow {
    query: QueryStep<ListContactSegmentsInput, ListContactSegmentsOperation>,
    complete: ReturnSegmentPage,
}

impl ListContactSegmentsFlow {
    fn new(operation: ListContactSegmentsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnSegmentPage;
        let config = QueryStepConfig::new(
            "ListContactSegments",
            StepAnnotations::new(
                "list-contact-segments",
                "List contact segments",
                "List contact segments from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ListContactSegmentsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_contact_segments_step(config)?,
            complete,
        })
    }
}

impl Flow for ListContactSegmentsFlow {
    type StartInput = ListContactSegmentsInput;

    fn flow_type(&self) -> &'static str {
        "RustResendListContactSegments"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListContactSegmentsFlow::new(
        client.list_contact_segments(),
    )?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, SegmentPage>("listContactSegments", |client| {
        ListContactSegmentsFlow::new(client.list_contact_segments())
    })
}
