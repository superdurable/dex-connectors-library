// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, DeleteInboxLabelInput, DeleteInboxLabelOperation, DeletedInboxLabel,
    new_delete_inbox_label_step,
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

// dex:group group-id:delete-inbox-label group-label:"Delete inbox label"
// dex:explanation text:"Return the DeletedInboxLabel result."
struct ReturnDeletedInboxLabel;

impl Step for ReturnDeletedInboxLabel {
    type Input = MutationResult<Option<DeletedInboxLabel>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct DeleteInboxLabelFlow {
    deletion: MutationStep<DeleteInboxLabelInput, DeleteInboxLabelOperation>,
    complete: ReturnDeletedInboxLabel,
}

impl DeleteInboxLabelFlow {
    fn new(operation: DeleteInboxLabelOperation) -> Result<Self, ValidationError> {
        let complete = ReturnDeletedInboxLabel;
        let config = MutationStepConfig::new(
            "DeleteInboxLabel",
            StepAnnotations::new(
                "delete-inbox-label",
                "Delete inbox label",
                "Delete inbox label from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &DeleteInboxLabelInput| input.clone(),
            BTreeMap::from([("deleted".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            deletion: new_delete_inbox_label_step(config)?,
            complete,
        })
    }
}

impl Flow for DeleteInboxLabelFlow {
    type StartInput = DeleteInboxLabelInput;

    fn flow_type(&self) -> &'static str {
        "RustResendDeleteInboxLabel"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.deletion).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DeleteInboxLabelFlow::new(client.delete_inbox_label())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, DeletedInboxLabel>("deleteInboxLabel", |client| {
        DeleteInboxLabelFlow::new(client.delete_inbox_label())
    })
}
