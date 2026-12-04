// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, UpdateWebhookInput, UpdateWebhookOperation, WebhookReference, new_update_webhook_step,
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

// dex:group group-id:update-webhook group-label:"Update webhook"
// dex:explanation text:"Return the WebhookReference result."
struct ReturnWebhookReference;

impl Step for ReturnWebhookReference {
    type Input = MutationResult<Option<WebhookReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdateWebhookFlow {
    action: MutationStep<UpdateWebhookInput, UpdateWebhookOperation>,
    complete: ReturnWebhookReference,
}

impl UpdateWebhookFlow {
    fn new(operation: UpdateWebhookOperation) -> Result<Self, ValidationError> {
        let complete = ReturnWebhookReference;
        let config = MutationStepConfig::new(
            "UpdateWebhook",
            StepAnnotations::new(
                "update-webhook",
                "Update webhook",
                "Update webhook in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &UpdateWebhookInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_update_webhook_step(config)?,
            complete,
        })
    }
}

impl Flow for UpdateWebhookFlow {
    type StartInput = UpdateWebhookInput;

    fn flow_type(&self) -> &'static str {
        "RustResendUpdateWebhook"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdateWebhookFlow::new(client.update_webhook())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, WebhookReference>("updateWebhook", |client| {
        UpdateWebhookFlow::new(client.update_webhook())
    })
}
