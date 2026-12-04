// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    BroadcastReference, Client, SendBroadcastInput, SendBroadcastOperation, new_send_broadcast_step,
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

// dex:group group-id:send-broadcast group-label:"Send broadcast"
// dex:explanation text:"Return the BroadcastReference result."
struct ReturnBroadcastReference;

impl Step for ReturnBroadcastReference {
    type Input = MutationResult<Option<BroadcastReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct SendBroadcastFlow {
    action: MutationStep<SendBroadcastInput, SendBroadcastOperation>,
    complete: ReturnBroadcastReference,
}

impl SendBroadcastFlow {
    fn new(operation: SendBroadcastOperation) -> Result<Self, ValidationError> {
        let complete = ReturnBroadcastReference;
        let config = MutationStepConfig::new(
            "SendBroadcast",
            StepAnnotations::new(
                "send-broadcast",
                "Send broadcast",
                "Send broadcast in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &SendBroadcastInput| input.clone(),
            BTreeMap::from([("sent".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_send_broadcast_step(config)?,
            complete,
        })
    }
}

impl Flow for SendBroadcastFlow {
    type StartInput = SendBroadcastInput;

    fn flow_type(&self) -> &'static str {
        "RustResendSendBroadcast"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SendBroadcastFlow::new(client.send_broadcast())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, BroadcastReference>("sendBroadcast", |client| {
        SendBroadcastFlow::new(client.send_broadcast())
    })
}
