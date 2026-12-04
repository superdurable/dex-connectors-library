// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, DeleteBroadcastInput, DeleteBroadcastOperation, DeletedBroadcast,
    new_delete_broadcast_step,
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

// dex:group group-id:delete-broadcast group-label:"Delete broadcast"
// dex:explanation text:"Return the DeletedBroadcast result."
struct ReturnDeletedBroadcast;

impl Step for ReturnDeletedBroadcast {
    type Input = MutationResult<Option<DeletedBroadcast>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct DeleteBroadcastFlow {
    deletion: MutationStep<DeleteBroadcastInput, DeleteBroadcastOperation>,
    complete: ReturnDeletedBroadcast,
}

impl DeleteBroadcastFlow {
    fn new(operation: DeleteBroadcastOperation) -> Result<Self, ValidationError> {
        let complete = ReturnDeletedBroadcast;
        let config = MutationStepConfig::new(
            "DeleteBroadcast",
            StepAnnotations::new(
                "delete-broadcast",
                "Delete broadcast",
                "Delete broadcast from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &DeleteBroadcastInput| input.clone(),
            BTreeMap::from([("deleted".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            deletion: new_delete_broadcast_step(config)?,
            complete,
        })
    }
}

impl Flow for DeleteBroadcastFlow {
    type StartInput = DeleteBroadcastInput;

    fn flow_type(&self) -> &'static str {
        "RustResendDeleteBroadcast"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.deletion).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DeleteBroadcastFlow::new(client.delete_broadcast())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, DeletedBroadcast>("deleteBroadcast", |client| {
        DeleteBroadcastFlow::new(client.delete_broadcast())
    })
}
