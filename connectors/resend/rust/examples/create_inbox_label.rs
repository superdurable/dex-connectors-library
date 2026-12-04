// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, CreateInboxLabelInput, CreateInboxLabelOperation, InboxLabelReference,
    new_create_inbox_label_step,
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

// dex:group group-id:create-inbox-label group-label:"Create inbox label"
// dex:explanation text:"Return the InboxLabelReference result."
struct ReturnInboxLabelReference;

impl Step for ReturnInboxLabelReference {
    type Input = MutationResult<Option<InboxLabelReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CreateInboxLabelFlow {
    action: MutationStep<CreateInboxLabelInput, CreateInboxLabelOperation>,
    complete: ReturnInboxLabelReference,
}

impl CreateInboxLabelFlow {
    fn new(operation: CreateInboxLabelOperation) -> Result<Self, ValidationError> {
        let complete = ReturnInboxLabelReference;
        let config = MutationStepConfig::new(
            "CreateInboxLabel",
            StepAnnotations::new(
                "create-inbox-label",
                "Create inbox label",
                "Create inbox label in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &CreateInboxLabelInput| input.clone(),
            BTreeMap::from([("created".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_create_inbox_label_step(config)?,
            complete,
        })
    }
}

impl Flow for CreateInboxLabelFlow {
    type StartInput = CreateInboxLabelInput;

    fn flow_type(&self) -> &'static str {
        "RustResendCreateInboxLabel"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreateInboxLabelFlow::new(client.create_inbox_label())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, InboxLabelReference>("createInboxLabel", |client| {
        CreateInboxLabelFlow::new(client.create_inbox_label())
    })
}
