// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    BroadcastReference, Client, CreateBroadcastInput, CreateBroadcastOperation,
    new_create_broadcast_step,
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

// dex:group group-id:create-broadcast group-label:"Create broadcast"
// dex:explanation text:"Return the BroadcastReference result."
struct ReturnBroadcastReference;

impl Step for ReturnBroadcastReference {
    type Input = MutationResult<Option<BroadcastReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CreateBroadcastFlow {
    action: MutationStep<CreateBroadcastInput, CreateBroadcastOperation>,
    complete: ReturnBroadcastReference,
}

impl CreateBroadcastFlow {
    fn new(operation: CreateBroadcastOperation) -> Result<Self, ValidationError> {
        let complete = ReturnBroadcastReference;
        let config = MutationStepConfig::new(
            "CreateBroadcast",
            StepAnnotations::new(
                "create-broadcast",
                "Create broadcast",
                "Create broadcast in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &CreateBroadcastInput| input.clone(),
            BTreeMap::from([("created".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_create_broadcast_step(config)?,
            complete,
        })
    }
}

impl Flow for CreateBroadcastFlow {
    type StartInput = CreateBroadcastInput;

    fn flow_type(&self) -> &'static str {
        "RustResendCreateBroadcast"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreateBroadcastFlow::new(client.create_broadcast())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, BroadcastReference>("createBroadcast", |client| {
        CreateBroadcastFlow::new(client.create_broadcast())
    })
}
