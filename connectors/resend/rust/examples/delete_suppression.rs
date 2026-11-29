// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, DeleteSuppressionInput, DeleteSuppressionOperation, DeletedSuppression,
    new_delete_suppression_step,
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

// dex:group group-id:delete-suppression group-label:"Delete suppression"
// dex:explanation text:"Return the DeletedSuppression result."
struct ReturnDeletedSuppression;

impl Step for ReturnDeletedSuppression {
    type Input = MutationResult<Option<DeletedSuppression>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct DeleteSuppressionFlow {
    deletion: MutationStep<DeleteSuppressionInput, DeleteSuppressionOperation>,
    complete: ReturnDeletedSuppression,
}

impl DeleteSuppressionFlow {
    fn new(operation: DeleteSuppressionOperation) -> Result<Self, ValidationError> {
        let complete = ReturnDeletedSuppression;
        let config = MutationStepConfig::new(
            "DeleteSuppression",
            StepAnnotations::new(
                "delete-suppression",
                "Delete suppression",
                "Delete suppression from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &DeleteSuppressionInput| input.clone(),
            BTreeMap::from([("deleted".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            deletion: new_delete_suppression_step(config)?,
            complete,
        })
    }
}

impl Flow for DeleteSuppressionFlow {
    type StartInput = DeleteSuppressionInput;

    fn flow_type(&self) -> &'static str {
        "RustResendDeleteSuppression"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.deletion).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DeleteSuppressionFlow::new(client.delete_suppression())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, DeletedSuppression>("deleteSuppression", |client| {
        DeleteSuppressionFlow::new(client.delete_suppression())
    })
}
