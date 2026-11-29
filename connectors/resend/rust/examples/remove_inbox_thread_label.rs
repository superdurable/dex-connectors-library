// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, InboxThreadLabelList, RemoveInboxThreadLabelInput, RemoveInboxThreadLabelOperation,
    new_remove_inbox_thread_label_step,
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

// dex:group group-id:remove-inbox-thread-label group-label:"Remove inbox thread label"
// dex:explanation text:"Return the InboxThreadLabelList result."
struct ReturnInboxThreadLabelList;

impl Step for ReturnInboxThreadLabelList {
    type Input = MutationResult<Option<InboxThreadLabelList>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct RemoveInboxThreadLabelFlow {
    action: MutationStep<RemoveInboxThreadLabelInput, RemoveInboxThreadLabelOperation>,
    complete: ReturnInboxThreadLabelList,
}

impl RemoveInboxThreadLabelFlow {
    fn new(operation: RemoveInboxThreadLabelOperation) -> Result<Self, ValidationError> {
        let complete = ReturnInboxThreadLabelList;
        let config = MutationStepConfig::new(
            "RemoveInboxThreadLabel",
            StepAnnotations::new(
                "remove-inbox-thread-label",
                "Remove inbox thread label",
                "Remove inbox thread label in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &RemoveInboxThreadLabelInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_remove_inbox_thread_label_step(config)?,
            complete,
        })
    }
}

impl Flow for RemoveInboxThreadLabelFlow {
    type StartInput = RemoveInboxThreadLabelInput;

    fn flow_type(&self) -> &'static str {
        "RustResendRemoveInboxThreadLabel"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(RemoveInboxThreadLabelFlow::new(
        client.remove_inbox_thread_label(),
    )?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, InboxThreadLabelList>("removeInboxThreadLabel", |client| {
        RemoveInboxThreadLabelFlow::new(client.remove_inbox_thread_label())
    })
}
