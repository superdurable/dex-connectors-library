// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, DeleteInboxDraftInput, DeleteInboxDraftOperation, DeletedInboxDraft,
    new_delete_inbox_draft_step,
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

// dex:group group-id:delete-inbox-draft group-label:"Delete inbox draft"
// dex:explanation text:"Return the DeletedInboxDraft result."
struct ReturnDeletedInboxDraft;

impl Step for ReturnDeletedInboxDraft {
    type Input = MutationResult<Option<DeletedInboxDraft>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct DeleteInboxDraftFlow {
    deletion: MutationStep<DeleteInboxDraftInput, DeleteInboxDraftOperation>,
    complete: ReturnDeletedInboxDraft,
}

impl DeleteInboxDraftFlow {
    fn new(operation: DeleteInboxDraftOperation) -> Result<Self, ValidationError> {
        let complete = ReturnDeletedInboxDraft;
        let config = MutationStepConfig::new(
            "DeleteInboxDraft",
            StepAnnotations::new(
                "delete-inbox-draft",
                "Delete inbox draft",
                "Delete inbox draft from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &DeleteInboxDraftInput| input.clone(),
            BTreeMap::from([("deleted".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            deletion: new_delete_inbox_draft_step(config)?,
            complete,
        })
    }
}

impl Flow for DeleteInboxDraftFlow {
    type StartInput = DeleteInboxDraftInput;

    fn flow_type(&self) -> &'static str {
        "RustResendDeleteInboxDraft"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.deletion).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DeleteInboxDraftFlow::new(client.delete_inbox_draft())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, DeletedInboxDraft>("deleteInboxDraft", |client| {
        DeleteInboxDraftFlow::new(client.delete_inbox_draft())
    })
}
