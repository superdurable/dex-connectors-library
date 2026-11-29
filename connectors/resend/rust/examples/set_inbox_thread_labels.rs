// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    ChangeInboxThreadLabelsInput, Client, InboxThreadLabelList, SetInboxThreadLabelsOperation,
    new_set_inbox_thread_labels_step,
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

// dex:group group-id:set-inbox-thread-labels group-label:"Set inbox thread labels"
// dex:explanation text:"Return the InboxThreadLabelList result."
struct ReturnInboxThreadLabelList;

impl Step for ReturnInboxThreadLabelList {
    type Input = MutationResult<Option<InboxThreadLabelList>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct SetInboxThreadLabelsFlow {
    action: MutationStep<ChangeInboxThreadLabelsInput, SetInboxThreadLabelsOperation>,
    complete: ReturnInboxThreadLabelList,
}

impl SetInboxThreadLabelsFlow {
    fn new(operation: SetInboxThreadLabelsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnInboxThreadLabelList;
        let config = MutationStepConfig::new(
            "SetInboxThreadLabels",
            StepAnnotations::new(
                "set-inbox-thread-labels",
                "Set inbox thread labels",
                "Set inbox thread labels in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ChangeInboxThreadLabelsInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_set_inbox_thread_labels_step(config)?,
            complete,
        })
    }
}

impl Flow for SetInboxThreadLabelsFlow {
    type StartInput = ChangeInboxThreadLabelsInput;

    fn flow_type(&self) -> &'static str {
        "RustResendSetInboxThreadLabels"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SetInboxThreadLabelsFlow::new(
        client.set_inbox_thread_labels(),
    )?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, InboxThreadLabelList>("setInboxThreadLabels", |client| {
        SetInboxThreadLabelsFlow::new(client.set_inbox_thread_labels())
    })
}
