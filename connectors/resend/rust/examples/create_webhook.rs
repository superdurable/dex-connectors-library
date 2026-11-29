// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, CreateWebhookInput, CreateWebhookOperation, WebhookReference, new_create_webhook_step,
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

// dex:group group-id:create-webhook group-label:"Create webhook"
// dex:explanation text:"Return the WebhookReference result."
struct ReturnWebhookReference;

impl Step for ReturnWebhookReference {
    type Input = MutationResult<Option<WebhookReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CreateWebhookFlow {
    action: MutationStep<CreateWebhookInput, CreateWebhookOperation>,
    complete: ReturnWebhookReference,
}

impl CreateWebhookFlow {
    fn new(operation: CreateWebhookOperation) -> Result<Self, ValidationError> {
        let complete = ReturnWebhookReference;
        let config = MutationStepConfig::new(
            "CreateWebhook",
            StepAnnotations::new(
                "create-webhook",
                "Create webhook",
                "Create webhook in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &CreateWebhookInput| input.clone(),
            BTreeMap::from([("created".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_create_webhook_step(config)?,
            complete,
        })
    }
}

impl Flow for CreateWebhookFlow {
    type StartInput = CreateWebhookInput;

    fn flow_type(&self) -> &'static str {
        "RustResendCreateWebhook"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreateWebhookFlow::new(client.create_webhook())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, WebhookReference>("createWebhook", |client| {
        CreateWebhookFlow::new(client.create_webhook())
    })
}
