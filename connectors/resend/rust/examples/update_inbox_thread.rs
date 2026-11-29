// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, InboxThreadReference, UpdateInboxThreadInput, UpdateInboxThreadOperation,
    new_update_inbox_thread_step,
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

// dex:group group-id:update-inbox-thread group-label:"Update inbox thread"
// dex:explanation text:"Return the InboxThreadReference result."
struct ReturnInboxThreadReference;

impl Step for ReturnInboxThreadReference {
    type Input = MutationResult<Option<InboxThreadReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdateInboxThreadFlow {
    action: MutationStep<UpdateInboxThreadInput, UpdateInboxThreadOperation>,
    complete: ReturnInboxThreadReference,
}

impl UpdateInboxThreadFlow {
    fn new(operation: UpdateInboxThreadOperation) -> Result<Self, ValidationError> {
        let complete = ReturnInboxThreadReference;
        let config = MutationStepConfig::new(
            "UpdateInboxThread",
            StepAnnotations::new(
                "update-inbox-thread",
                "Update inbox thread",
                "Update inbox thread in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &UpdateInboxThreadInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_update_inbox_thread_step(config)?,
            complete,
        })
    }
}

impl Flow for UpdateInboxThreadFlow {
    type StartInput = UpdateInboxThreadInput;

    fn flow_type(&self) -> &'static str {
        "RustResendUpdateInboxThread"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdateInboxThreadFlow::new(client.update_inbox_thread())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, InboxThreadReference>("updateInboxThread", |client| {
        UpdateInboxThreadFlow::new(client.update_inbox_thread())
    })
}
