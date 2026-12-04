// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, DeleteWebhookInput, DeleteWebhookOperation, DeletedWebhook, new_delete_webhook_step,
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

// dex:group group-id:delete-webhook group-label:"Delete webhook"
// dex:explanation text:"Return the DeletedWebhook result."
struct ReturnDeletedWebhook;

impl Step for ReturnDeletedWebhook {
    type Input = MutationResult<Option<DeletedWebhook>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct DeleteWebhookFlow {
    deletion: MutationStep<DeleteWebhookInput, DeleteWebhookOperation>,
    complete: ReturnDeletedWebhook,
}

impl DeleteWebhookFlow {
    fn new(operation: DeleteWebhookOperation) -> Result<Self, ValidationError> {
        let complete = ReturnDeletedWebhook;
        let config = MutationStepConfig::new(
            "DeleteWebhook",
            StepAnnotations::new(
                "delete-webhook",
                "Delete webhook",
                "Delete webhook from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &DeleteWebhookInput| input.clone(),
            BTreeMap::from([("deleted".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            deletion: new_delete_webhook_step(config)?,
            complete,
        })
    }
}

impl Flow for DeleteWebhookFlow {
    type StartInput = DeleteWebhookInput;

    fn flow_type(&self) -> &'static str {
        "RustResendDeleteWebhook"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.deletion).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DeleteWebhookFlow::new(client.delete_webhook())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, DeletedWebhook>("deleteWebhook", |client| {
        DeleteWebhookFlow::new(client.delete_webhook())
    })
}
