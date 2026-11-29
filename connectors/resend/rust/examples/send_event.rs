// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, EventSendReference, SendEventInput, SendEventOperation, new_send_event_step,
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

// dex:group group-id:send-event group-label:"Send event"
// dex:explanation text:"Return the EventSendReference result."
struct ReturnEventSendReference;

impl Step for ReturnEventSendReference {
    type Input = MutationResult<Option<EventSendReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct SendEventFlow {
    action: MutationStep<SendEventInput, SendEventOperation>,
    complete: ReturnEventSendReference,
}

impl SendEventFlow {
    fn new(operation: SendEventOperation) -> Result<Self, ValidationError> {
        let complete = ReturnEventSendReference;
        let config = MutationStepConfig::new(
            "SendEvent",
            StepAnnotations::new("send-event", "Send event", "Send event in Resend."),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &SendEventInput| input.clone(),
            BTreeMap::from([("sent".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_send_event_step(config)?,
            complete,
        })
    }
}

impl Flow for SendEventFlow {
    type StartInput = SendEventInput;

    fn flow_type(&self) -> &'static str {
        "RustResendSendEvent"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SendEventFlow::new(client.send_event())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, EventSendReference>("sendEvent", |client| {
        SendEventFlow::new(client.send_event())
    })
}
