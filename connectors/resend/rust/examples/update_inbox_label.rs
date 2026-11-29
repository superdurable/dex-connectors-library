// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, InboxLabelReference, UpdateInboxLabelInput, UpdateInboxLabelOperation,
    new_update_inbox_label_step,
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

// dex:group group-id:update-inbox-label group-label:"Update inbox label"
// dex:explanation text:"Return the InboxLabelReference result."
struct ReturnInboxLabelReference;

impl Step for ReturnInboxLabelReference {
    type Input = MutationResult<Option<InboxLabelReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdateInboxLabelFlow {
    action: MutationStep<UpdateInboxLabelInput, UpdateInboxLabelOperation>,
    complete: ReturnInboxLabelReference,
}

impl UpdateInboxLabelFlow {
    fn new(operation: UpdateInboxLabelOperation) -> Result<Self, ValidationError> {
        let complete = ReturnInboxLabelReference;
        let config = MutationStepConfig::new(
            "UpdateInboxLabel",
            StepAnnotations::new(
                "update-inbox-label",
                "Update inbox label",
                "Update inbox label in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &UpdateInboxLabelInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_update_inbox_label_step(config)?,
            complete,
        })
    }
}

impl Flow for UpdateInboxLabelFlow {
    type StartInput = UpdateInboxLabelInput;

    fn flow_type(&self) -> &'static str {
        "RustResendUpdateInboxLabel"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdateInboxLabelFlow::new(client.update_inbox_label())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, InboxLabelReference>("updateInboxLabel", |client| {
        UpdateInboxLabelFlow::new(client.update_inbox_label())
    })
}
