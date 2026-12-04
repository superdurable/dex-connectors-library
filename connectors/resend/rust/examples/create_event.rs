// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, CreateEventInput, CreateEventOperation, EventReference, new_create_event_step,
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

// dex:group group-id:create-event group-label:"Create event"
// dex:explanation text:"Return the EventReference result."
struct ReturnEventReference;

impl Step for ReturnEventReference {
    type Input = MutationResult<Option<EventReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CreateEventFlow {
    action: MutationStep<CreateEventInput, CreateEventOperation>,
    complete: ReturnEventReference,
}

impl CreateEventFlow {
    fn new(operation: CreateEventOperation) -> Result<Self, ValidationError> {
        let complete = ReturnEventReference;
        let config = MutationStepConfig::new(
            "CreateEvent",
            StepAnnotations::new("create-event", "Create event", "Create event in Resend."),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &CreateEventInput| input.clone(),
            BTreeMap::from([("created".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_create_event_step(config)?,
            complete,
        })
    }
}

impl Flow for CreateEventFlow {
    type StartInput = CreateEventInput;

    fn flow_type(&self) -> &'static str {
        "RustResendCreateEvent"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreateEventFlow::new(client.create_event())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, EventReference>("createEvent", |client| {
        CreateEventFlow::new(client.create_event())
    })
}
