// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, CreateSuppressionInput, CreateSuppressionOperation, SuppressionReference,
    new_create_suppression_step,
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

// dex:group group-id:create-suppression group-label:"Create suppression"
// dex:explanation text:"Return the SuppressionReference result."
struct ReturnSuppressionReference;

impl Step for ReturnSuppressionReference {
    type Input = MutationResult<Option<SuppressionReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CreateSuppressionFlow {
    action: MutationStep<CreateSuppressionInput, CreateSuppressionOperation>,
    complete: ReturnSuppressionReference,
}

impl CreateSuppressionFlow {
    fn new(operation: CreateSuppressionOperation) -> Result<Self, ValidationError> {
        let complete = ReturnSuppressionReference;
        let config = MutationStepConfig::new(
            "CreateSuppression",
            StepAnnotations::new(
                "create-suppression",
                "Create suppression",
                "Create suppression in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &CreateSuppressionInput| input.clone(),
            BTreeMap::from([("created".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_create_suppression_step(config)?,
            complete,
        })
    }
}

impl Flow for CreateSuppressionFlow {
    type StartInput = CreateSuppressionInput;

    fn flow_type(&self) -> &'static str {
        "RustResendCreateSuppression"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreateSuppressionFlow::new(client.create_suppression())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, SuppressionReference>("createSuppression", |client| {
        CreateSuppressionFlow::new(client.create_suppression())
    })
}
