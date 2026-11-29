// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, DeleteInboxThreadInput, DeleteInboxThreadOperation, DeletedInboxThread,
    new_delete_inbox_thread_step,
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

// dex:group group-id:delete-inbox-thread group-label:"Delete inbox thread"
// dex:explanation text:"Return the DeletedInboxThread result."
struct ReturnDeletedInboxThread;

impl Step for ReturnDeletedInboxThread {
    type Input = MutationResult<Option<DeletedInboxThread>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct DeleteInboxThreadFlow {
    deletion: MutationStep<DeleteInboxThreadInput, DeleteInboxThreadOperation>,
    complete: ReturnDeletedInboxThread,
}

impl DeleteInboxThreadFlow {
    fn new(operation: DeleteInboxThreadOperation) -> Result<Self, ValidationError> {
        let complete = ReturnDeletedInboxThread;
        let config = MutationStepConfig::new(
            "DeleteInboxThread",
            StepAnnotations::new(
                "delete-inbox-thread",
                "Delete inbox thread",
                "Delete inbox thread from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &DeleteInboxThreadInput| input.clone(),
            BTreeMap::from([("deleted".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            deletion: new_delete_inbox_thread_step(config)?,
            complete,
        })
    }
}

impl Flow for DeleteInboxThreadFlow {
    type StartInput = DeleteInboxThreadInput;

    fn flow_type(&self) -> &'static str {
        "RustResendDeleteInboxThread"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.deletion).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DeleteInboxThreadFlow::new(client.delete_inbox_thread())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, DeletedInboxThread>("deleteInboxThread", |client| {
        DeleteInboxThreadFlow::new(client.delete_inbox_thread())
    })
}
