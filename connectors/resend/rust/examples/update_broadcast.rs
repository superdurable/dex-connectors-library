// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    BroadcastReference, Client, UpdateBroadcastInput, UpdateBroadcastOperation,
    new_update_broadcast_step,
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

// dex:group group-id:update-broadcast group-label:"Update broadcast"
// dex:explanation text:"Return the BroadcastReference result."
struct ReturnBroadcastReference;

impl Step for ReturnBroadcastReference {
    type Input = MutationResult<Option<BroadcastReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdateBroadcastFlow {
    action: MutationStep<UpdateBroadcastInput, UpdateBroadcastOperation>,
    complete: ReturnBroadcastReference,
}

impl UpdateBroadcastFlow {
    fn new(operation: UpdateBroadcastOperation) -> Result<Self, ValidationError> {
        let complete = ReturnBroadcastReference;
        let config = MutationStepConfig::new(
            "UpdateBroadcast",
            StepAnnotations::new(
                "update-broadcast",
                "Update broadcast",
                "Update broadcast in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &UpdateBroadcastInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_update_broadcast_step(config)?,
            complete,
        })
    }
}

impl Flow for UpdateBroadcastFlow {
    type StartInput = UpdateBroadcastInput;

    fn flow_type(&self) -> &'static str {
        "RustResendUpdateBroadcast"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdateBroadcastFlow::new(client.update_broadcast())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, BroadcastReference>("updateBroadcast", |client| {
        UpdateBroadcastFlow::new(client.update_broadcast())
    })
}
