// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, DeleteEventInput, DeleteEventOperation, DeletedEvent, new_delete_event_step,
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

// dex:group group-id:delete-event group-label:"Delete event"
// dex:explanation text:"Return the DeletedEvent result."
struct ReturnDeletedEvent;

impl Step for ReturnDeletedEvent {
    type Input = MutationResult<Option<DeletedEvent>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct DeleteEventFlow {
    deletion: MutationStep<DeleteEventInput, DeleteEventOperation>,
    complete: ReturnDeletedEvent,
}

impl DeleteEventFlow {
    fn new(operation: DeleteEventOperation) -> Result<Self, ValidationError> {
        let complete = ReturnDeletedEvent;
        let config = MutationStepConfig::new(
            "DeleteEvent",
            StepAnnotations::new("delete-event", "Delete event", "Delete event from Resend."),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &DeleteEventInput| input.clone(),
            BTreeMap::from([("deleted".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            deletion: new_delete_event_step(config)?,
            complete,
        })
    }
}

impl Flow for DeleteEventFlow {
    type StartInput = DeleteEventInput;

    fn flow_type(&self) -> &'static str {
        "RustResendDeleteEvent"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.deletion).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DeleteEventFlow::new(client.delete_event())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, DeletedEvent>("deleteEvent", |client| {
        DeleteEventFlow::new(client.delete_event())
    })
}
