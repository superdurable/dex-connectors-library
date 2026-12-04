// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_klaviyo::{
    Client, CreateEventInput, CreateEventOperation, EventAcceptance, new_create_event_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "klaviyo";

// dex:group group-id:create-event group-label:"CreateEvent"
// dex:explanation text:"Complete the Flow with the selected Klaviyo result."
struct CompleteCreateEvent;

impl Step for CompleteCreateEvent {
    type Input = MutationResult<Option<EventAcceptance>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CreateEventFlow {
    event: MutationStep<CreateEventInput, CreateEventOperation>,
    complete: CompleteCreateEvent,
}

impl CreateEventFlow {
    fn new(operation: CreateEventOperation) -> Result<Self, ValidationError> {
        let complete = CompleteCreateEvent;
        let config = MutationStepConfig::new(
            "CreateEvent",
            StepAnnotations::new(
                "create-event",
                "CreateEvent",
                "Submit the Klaviyo event with a stable unique ID.",
            ),
            operation,
            ConnectionRef::new("klaviyo", CONNECTION_NAME),
            |input: &CreateEventInput| input.clone(),
            BTreeMap::from([("accepted".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            event: new_create_event_step(config)?,
            complete,
        })
    }
}

impl Flow for CreateEventFlow {
    type StartInput = CreateEventInput;

    fn flow_type(&self) -> &'static str {
        "RustKlaviyoCreateEvent"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.event).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreateEventFlow::new(client.create_event())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::ProfilesApi::start("CreateEvent")?;
    let client = fixture.client()?;
    let result: EventAcceptance = support::read_once(
        || CreateEventFlow::new(client.create_event()),
        CreateEventInput {
            email: "reader@example.invalid".into(),
            metric_name: "Welcome".into(),
            properties: None,
        },
    )?;
    assert!(result.accepted);
    fixture.verify();
    Ok(())
}
