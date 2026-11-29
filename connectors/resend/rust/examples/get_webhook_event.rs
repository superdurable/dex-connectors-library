// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, GetWebhookEventInput, GetWebhookEventOperation, WebhookEvent,
    new_get_webhook_event_step,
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

// dex:group group-id:get-webhook-event group-label:"Get webhook event"
// dex:explanation text:"Return the WebhookEvent result."
struct ReturnWebhookEvent;

impl Step for ReturnWebhookEvent {
    type Input = QueryResult<Option<WebhookEvent>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetWebhookEventFlow {
    query: QueryStep<GetWebhookEventInput, GetWebhookEventOperation>,
    complete: ReturnWebhookEvent,
}

impl GetWebhookEventFlow {
    fn new(operation: GetWebhookEventOperation) -> Result<Self, ValidationError> {
        let complete = ReturnWebhookEvent;
        let config = QueryStepConfig::new(
            "GetWebhookEvent",
            StepAnnotations::new(
                "get-webhook-event",
                "Get webhook event",
                "Get webhook event from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &GetWebhookEventInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_webhook_event_step(config)?,
            complete,
        })
    }
}

impl Flow for GetWebhookEventFlow {
    type StartInput = GetWebhookEventInput;

    fn flow_type(&self) -> &'static str {
        "RustResendGetWebhookEvent"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetWebhookEventFlow::new(client.get_webhook_event())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, WebhookEvent>("getWebhookEvent", |client| {
        GetWebhookEventFlow::new(client.get_webhook_event())
    })
}
