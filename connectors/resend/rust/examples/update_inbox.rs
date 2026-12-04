// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, InboxReference, UpdateInboxInput, UpdateInboxOperation, new_update_inbox_step,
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

// dex:group group-id:update-inbox group-label:"Update inbox"
// dex:explanation text:"Return the InboxReference result."
struct ReturnInboxReference;

impl Step for ReturnInboxReference {
    type Input = MutationResult<Option<InboxReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdateInboxFlow {
    action: MutationStep<UpdateInboxInput, UpdateInboxOperation>,
    complete: ReturnInboxReference,
}

impl UpdateInboxFlow {
    fn new(operation: UpdateInboxOperation) -> Result<Self, ValidationError> {
        let complete = ReturnInboxReference;
        let config = MutationStepConfig::new(
            "UpdateInbox",
            StepAnnotations::new("update-inbox", "Update inbox", "Update inbox in Resend."),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &UpdateInboxInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_update_inbox_step(config)?,
            complete,
        })
    }
}

impl Flow for UpdateInboxFlow {
    type StartInput = UpdateInboxInput;

    fn flow_type(&self) -> &'static str {
        "RustResendUpdateInbox"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdateInboxFlow::new(client.update_inbox())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, InboxReference>("updateInbox", |client| {
        UpdateInboxFlow::new(client.update_inbox())
    })
}
