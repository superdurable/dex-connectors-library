// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, CreateInboxDraftInput, CreateInboxDraftOperation, InboxDraftReference,
    new_create_inbox_draft_step,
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

// dex:group group-id:create-inbox-draft group-label:"Create inbox draft"
// dex:explanation text:"Return the InboxDraftReference result."
struct ReturnInboxDraftReference;

impl Step for ReturnInboxDraftReference {
    type Input = MutationResult<Option<InboxDraftReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CreateInboxDraftFlow {
    action: MutationStep<CreateInboxDraftInput, CreateInboxDraftOperation>,
    complete: ReturnInboxDraftReference,
}

impl CreateInboxDraftFlow {
    fn new(operation: CreateInboxDraftOperation) -> Result<Self, ValidationError> {
        let complete = ReturnInboxDraftReference;
        let config = MutationStepConfig::new(
            "CreateInboxDraft",
            StepAnnotations::new(
                "create-inbox-draft",
                "Create inbox draft",
                "Create inbox draft in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &CreateInboxDraftInput| input.clone(),
            BTreeMap::from([("created".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_create_inbox_draft_step(config)?,
            complete,
        })
    }
}

impl Flow for CreateInboxDraftFlow {
    type StartInput = CreateInboxDraftInput;

    fn flow_type(&self) -> &'static str {
        "RustResendCreateInboxDraft"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreateInboxDraftFlow::new(client.create_inbox_draft())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, InboxDraftReference>("createInboxDraft", |client| {
        CreateInboxDraftFlow::new(client.create_inbox_draft())
    })
}
