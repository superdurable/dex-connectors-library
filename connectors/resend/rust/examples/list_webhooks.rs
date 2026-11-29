// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, ListWebhooksInput, ListWebhooksOperation, WebhookPage, new_list_webhooks_step,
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

// dex:group group-id:list-webhooks group-label:"List webhooks"
// dex:explanation text:"Return the WebhookPage result."
struct ReturnWebhookPage;

impl Step for ReturnWebhookPage {
    type Input = QueryResult<Option<WebhookPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListWebhooksFlow {
    query: QueryStep<ListWebhooksInput, ListWebhooksOperation>,
    complete: ReturnWebhookPage,
}

impl ListWebhooksFlow {
    fn new(operation: ListWebhooksOperation) -> Result<Self, ValidationError> {
        let complete = ReturnWebhookPage;
        let config = QueryStepConfig::new(
            "ListWebhooks",
            StepAnnotations::new(
                "list-webhooks",
                "List webhooks",
                "List webhooks from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ListWebhooksInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_webhooks_step(config)?,
            complete,
        })
    }
}

impl Flow for ListWebhooksFlow {
    type StartInput = ListWebhooksInput;

    fn flow_type(&self) -> &'static str {
        "RustResendListWebhooks"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListWebhooksFlow::new(client.list_webhooks())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, WebhookPage>("listWebhooks", |client| {
        ListWebhooksFlow::new(client.list_webhooks())
    })
}
