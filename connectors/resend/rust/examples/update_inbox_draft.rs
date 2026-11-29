// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, InboxDraftReference, UpdateInboxDraftInput, UpdateInboxDraftOperation,
    new_update_inbox_draft_step,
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

// dex:group group-id:update-inbox-draft group-label:"Update inbox draft"
// dex:explanation text:"Return the InboxDraftReference result."
struct ReturnInboxDraftReference;

impl Step for ReturnInboxDraftReference {
    type Input = MutationResult<Option<InboxDraftReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdateInboxDraftFlow {
    action: MutationStep<UpdateInboxDraftInput, UpdateInboxDraftOperation>,
    complete: ReturnInboxDraftReference,
}

impl UpdateInboxDraftFlow {
    fn new(operation: UpdateInboxDraftOperation) -> Result<Self, ValidationError> {
        let complete = ReturnInboxDraftReference;
        let config = MutationStepConfig::new(
            "UpdateInboxDraft",
            StepAnnotations::new(
                "update-inbox-draft",
                "Update inbox draft",
                "Update inbox draft in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &UpdateInboxDraftInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_update_inbox_draft_step(config)?,
            complete,
        })
    }
}

impl Flow for UpdateInboxDraftFlow {
    type StartInput = UpdateInboxDraftInput;

    fn flow_type(&self) -> &'static str {
        "RustResendUpdateInboxDraft"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdateInboxDraftFlow::new(client.update_inbox_draft())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, InboxDraftReference>("updateInboxDraft", |client| {
        UpdateInboxDraftFlow::new(client.update_inbox_draft())
    })
}
