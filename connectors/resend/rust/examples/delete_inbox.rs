// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, DeleteInboxInput, DeleteInboxOperation, DeletedInbox, new_delete_inbox_step,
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

// dex:group group-id:delete-inbox group-label:"Delete inbox"
// dex:explanation text:"Return the DeletedInbox result."
struct ReturnDeletedInbox;

impl Step for ReturnDeletedInbox {
    type Input = MutationResult<Option<DeletedInbox>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct DeleteInboxFlow {
    deletion: MutationStep<DeleteInboxInput, DeleteInboxOperation>,
    complete: ReturnDeletedInbox,
}

impl DeleteInboxFlow {
    fn new(operation: DeleteInboxOperation) -> Result<Self, ValidationError> {
        let complete = ReturnDeletedInbox;
        let config = MutationStepConfig::new(
            "DeleteInbox",
            StepAnnotations::new("delete-inbox", "Delete inbox", "Delete inbox from Resend."),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &DeleteInboxInput| input.clone(),
            BTreeMap::from([("deleted".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            deletion: new_delete_inbox_step(config)?,
            complete,
        })
    }
}

impl Flow for DeleteInboxFlow {
    type StartInput = DeleteInboxInput;

    fn flow_type(&self) -> &'static str {
        "RustResendDeleteInbox"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.deletion).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DeleteInboxFlow::new(client.delete_inbox())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, DeletedInbox>("deleteInbox", |client| {
        DeleteInboxFlow::new(client.delete_inbox())
    })
}
