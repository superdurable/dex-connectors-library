// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, ListWebhookEventAttemptsInput, ListWebhookEventAttemptsOperation,
    WebhookEventAttemptPage, new_list_webhook_event_attempts_step,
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

// dex:group group-id:list-webhook-event-attempts group-label:"List webhook event attempts"
// dex:explanation text:"Return the WebhookEventAttemptPage result."
struct ReturnWebhookEventAttemptPage;

impl Step for ReturnWebhookEventAttemptPage {
    type Input = QueryResult<Option<WebhookEventAttemptPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListWebhookEventAttemptsFlow {
    query: QueryStep<ListWebhookEventAttemptsInput, ListWebhookEventAttemptsOperation>,
    complete: ReturnWebhookEventAttemptPage,
}

impl ListWebhookEventAttemptsFlow {
    fn new(operation: ListWebhookEventAttemptsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnWebhookEventAttemptPage;
        let config = QueryStepConfig::new(
            "ListWebhookEventAttempts",
            StepAnnotations::new(
                "list-webhook-event-attempts",
                "List webhook event attempts",
                "List webhook event attempts from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ListWebhookEventAttemptsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_webhook_event_attempts_step(config)?,
            complete,
        })
    }
}

impl Flow for ListWebhookEventAttemptsFlow {
    type StartInput = ListWebhookEventAttemptsInput;

    fn flow_type(&self) -> &'static str {
        "RustResendListWebhookEventAttempts"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListWebhookEventAttemptsFlow::new(
        client.list_webhook_event_attempts(),
    )?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, WebhookEventAttemptPage>(
        "listWebhookEventAttempts",
        |client| ListWebhookEventAttemptsFlow::new(client.list_webhook_event_attempts()),
    )
}
