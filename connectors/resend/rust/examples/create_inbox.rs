// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, CreateInboxInput, CreateInboxOperation, InboxReference, new_create_inbox_step,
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

// dex:group group-id:create-inbox group-label:"Create inbox"
// dex:explanation text:"Return the InboxReference result."
struct ReturnInboxReference;

impl Step for ReturnInboxReference {
    type Input = MutationResult<Option<InboxReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CreateInboxFlow {
    action: MutationStep<CreateInboxInput, CreateInboxOperation>,
    complete: ReturnInboxReference,
}

impl CreateInboxFlow {
    fn new(operation: CreateInboxOperation) -> Result<Self, ValidationError> {
        let complete = ReturnInboxReference;
        let config = MutationStepConfig::new(
            "CreateInbox",
            StepAnnotations::new("create-inbox", "Create inbox", "Create inbox in Resend."),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &CreateInboxInput| input.clone(),
            BTreeMap::from([("created".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_create_inbox_step(config)?,
            complete,
        })
    }
}

impl Flow for CreateInboxFlow {
    type StartInput = CreateInboxInput;

    fn flow_type(&self) -> &'static str {
        "RustResendCreateInbox"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreateInboxFlow::new(client.create_inbox())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, InboxReference>("createInbox", |client| {
        CreateInboxFlow::new(client.create_inbox())
    })
}
