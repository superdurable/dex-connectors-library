// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{Client, Event, GetEventInput, GetEventOperation, new_get_event_step};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "resend";

// dex:group group-id:get-event group-label:"Get event"
// dex:explanation text:"Return the Event result."
struct ReturnEvent;

impl Step for ReturnEvent {
    type Input = QueryResult<Option<Event>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetEventFlow {
    query: QueryStep<GetEventInput, GetEventOperation>,
    complete: ReturnEvent,
}

impl GetEventFlow {
    fn new(operation: GetEventOperation) -> Result<Self, ValidationError> {
        let complete = ReturnEvent;
        let config = QueryStepConfig::new(
            "GetEvent",
            StepAnnotations::new("get-event", "Get event", "Get event from Resend."),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &GetEventInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_event_step(config)?,
            complete,
        })
    }
}

impl Flow for GetEventFlow {
    type StartInput = GetEventInput;

    fn flow_type(&self) -> &'static str {
        "RustResendGetEvent"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetEventFlow::new(client.get_event())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, Event>("getEvent", |client| {
        GetEventFlow::new(client.get_event())
    })
}
