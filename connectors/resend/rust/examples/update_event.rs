// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, EventReference, UpdateEventInput, UpdateEventOperation, new_update_event_step,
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

// dex:group group-id:update-event group-label:"Update event"
// dex:explanation text:"Return the EventReference result."
struct ReturnEventReference;

impl Step for ReturnEventReference {
    type Input = MutationResult<Option<EventReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdateEventFlow {
    action: MutationStep<UpdateEventInput, UpdateEventOperation>,
    complete: ReturnEventReference,
}

impl UpdateEventFlow {
    fn new(operation: UpdateEventOperation) -> Result<Self, ValidationError> {
        let complete = ReturnEventReference;
        let config = MutationStepConfig::new(
            "UpdateEvent",
            StepAnnotations::new("update-event", "Update event", "Update event in Resend."),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &UpdateEventInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_update_event_step(config)?,
            complete,
        })
    }
}

impl Flow for UpdateEventFlow {
    type StartInput = UpdateEventInput;

    fn flow_type(&self) -> &'static str {
        "RustResendUpdateEvent"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdateEventFlow::new(client.update_event())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, EventReference>("updateEvent", |client| {
        UpdateEventFlow::new(client.update_event())
    })
}
