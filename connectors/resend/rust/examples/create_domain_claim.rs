// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, CreateDomainClaimInput, CreateDomainClaimOperation, DomainClaim,
    new_create_domain_claim_step,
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

// dex:group group-id:create-domain-claim group-label:"Create domain claim"
// dex:explanation text:"Return the DomainClaim result."
struct ReturnDomainClaim;

impl Step for ReturnDomainClaim {
    type Input = MutationResult<Option<DomainClaim>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CreateDomainClaimFlow {
    action: MutationStep<CreateDomainClaimInput, CreateDomainClaimOperation>,
    complete: ReturnDomainClaim,
}

impl CreateDomainClaimFlow {
    fn new(operation: CreateDomainClaimOperation) -> Result<Self, ValidationError> {
        let complete = ReturnDomainClaim;
        let config = MutationStepConfig::new(
            "CreateDomainClaim",
            StepAnnotations::new(
                "create-domain-claim",
                "Create domain claim",
                "Create domain claim in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &CreateDomainClaimInput| input.clone(),
            BTreeMap::from([("created".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_create_domain_claim_step(config)?,
            complete,
        })
    }
}

impl Flow for CreateDomainClaimFlow {
    type StartInput = CreateDomainClaimInput;

    fn flow_type(&self) -> &'static str {
        "RustResendCreateDomainClaim"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreateDomainClaimFlow::new(client.create_domain_claim())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, DomainClaim>("createDomainClaim", |client| {
        CreateDomainClaimFlow::new(client.create_domain_claim())
    })
}
