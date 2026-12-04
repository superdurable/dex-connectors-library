// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, ReplayWebhookEventInput, ReplayWebhookEventOperation, WebhookEvent,
    new_replay_webhook_event_step,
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

// dex:group group-id:replay-webhook-event group-label:"Replay webhook event"
// dex:explanation text:"Return the WebhookEvent result."
struct ReturnWebhookEvent;

impl Step for ReturnWebhookEvent {
    type Input = MutationResult<Option<WebhookEvent>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ReplayWebhookEventFlow {
    action: MutationStep<ReplayWebhookEventInput, ReplayWebhookEventOperation>,
    complete: ReturnWebhookEvent,
}

impl ReplayWebhookEventFlow {
    fn new(operation: ReplayWebhookEventOperation) -> Result<Self, ValidationError> {
        let complete = ReturnWebhookEvent;
        let config = MutationStepConfig::new(
            "ReplayWebhookEvent",
            StepAnnotations::new(
                "replay-webhook-event",
                "Replay webhook event",
                "Replay webhook event in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ReplayWebhookEventInput| input.clone(),
            BTreeMap::from([("replayed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_replay_webhook_event_step(config)?,
            complete,
        })
    }
}

impl Flow for ReplayWebhookEventFlow {
    type StartInput = ReplayWebhookEventInput;

    fn flow_type(&self) -> &'static str {
        "RustResendReplayWebhookEvent"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ReplayWebhookEventFlow::new(client.replay_webhook_event())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, WebhookEvent>("replayWebhookEvent", |client| {
        ReplayWebhookEventFlow::new(client.replay_webhook_event())
    })
}
