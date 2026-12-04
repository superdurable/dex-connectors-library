// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, EventPage, ListEventsInput, ListEventsOperation, new_list_events_step,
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

// dex:group group-id:list-events group-label:"List events"
// dex:explanation text:"Return the EventPage result."
struct ReturnEventPage;

impl Step for ReturnEventPage {
    type Input = QueryResult<Option<EventPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListEventsFlow {
    query: QueryStep<ListEventsInput, ListEventsOperation>,
    complete: ReturnEventPage,
}

impl ListEventsFlow {
    fn new(operation: ListEventsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnEventPage;
        let config = QueryStepConfig::new(
            "ListEvents",
            StepAnnotations::new("list-events", "List events", "List events from Resend."),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ListEventsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_events_step(config)?,
            complete,
        })
    }
}

impl Flow for ListEventsFlow {
    type StartInput = ListEventsInput;

    fn flow_type(&self) -> &'static str {
        "RustResendListEvents"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListEventsFlow::new(client.list_events())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, EventPage>("listEvents", |client| {
        ListEventsFlow::new(client.list_events())
    })
}
