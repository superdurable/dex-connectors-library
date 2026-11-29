// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, ListWebhookEventsInput, ListWebhookEventsOperation, WebhookEventPage,
    new_list_webhook_events_step,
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

// dex:group group-id:list-webhook-events group-label:"List webhook events"
// dex:explanation text:"Return the WebhookEventPage result."
struct ReturnWebhookEventPage;

impl Step for ReturnWebhookEventPage {
    type Input = QueryResult<Option<WebhookEventPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListWebhookEventsFlow {
    query: QueryStep<ListWebhookEventsInput, ListWebhookEventsOperation>,
    complete: ReturnWebhookEventPage,
}

impl ListWebhookEventsFlow {
    fn new(operation: ListWebhookEventsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnWebhookEventPage;
        let config = QueryStepConfig::new(
            "ListWebhookEvents",
            StepAnnotations::new(
                "list-webhook-events",
                "List webhook events",
                "List webhook events from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ListWebhookEventsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_webhook_events_step(config)?,
            complete,
        })
    }
}

impl Flow for ListWebhookEventsFlow {
    type StartInput = ListWebhookEventsInput;

    fn flow_type(&self) -> &'static str {
        "RustResendListWebhookEvents"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListWebhookEventsFlow::new(client.list_webhook_events())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, WebhookEventPage>("listWebhookEvents", |client| {
        ListWebhookEventsFlow::new(client.list_webhook_events())
    })
}
