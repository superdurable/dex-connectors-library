// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, GetWebhookInput, GetWebhookOperation, Webhook, new_get_webhook_step,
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

// dex:group group-id:get-webhook group-label:"Get webhook"
// dex:explanation text:"Return the Webhook result."
struct ReturnWebhook;

impl Step for ReturnWebhook {
    type Input = QueryResult<Option<Webhook>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetWebhookFlow {
    query: QueryStep<GetWebhookInput, GetWebhookOperation>,
    complete: ReturnWebhook,
}

impl GetWebhookFlow {
    fn new(operation: GetWebhookOperation) -> Result<Self, ValidationError> {
        let complete = ReturnWebhook;
        let config = QueryStepConfig::new(
            "GetWebhook",
            StepAnnotations::new("get-webhook", "Get webhook", "Get webhook from Resend."),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &GetWebhookInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_webhook_step(config)?,
            complete,
        })
    }
}

impl Flow for GetWebhookFlow {
    type StartInput = GetWebhookInput;

    fn flow_type(&self) -> &'static str {
        "RustResendGetWebhook"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetWebhookFlow::new(client.get_webhook())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, Webhook>("getWebhook", |client| {
        GetWebhookFlow::new(client.get_webhook())
    })
}
