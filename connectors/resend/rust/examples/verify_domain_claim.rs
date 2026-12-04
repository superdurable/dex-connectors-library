// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, DomainClaim, VerifyDomainClaimInput, VerifyDomainClaimOperation,
    new_verify_domain_claim_step,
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

// dex:group group-id:verify-domain-claim group-label:"Verify domain claim"
// dex:explanation text:"Return the DomainClaim result."
struct ReturnDomainClaim;

impl Step for ReturnDomainClaim {
    type Input = MutationResult<Option<DomainClaim>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct VerifyDomainClaimFlow {
    action: MutationStep<VerifyDomainClaimInput, VerifyDomainClaimOperation>,
    complete: ReturnDomainClaim,
}

impl VerifyDomainClaimFlow {
    fn new(operation: VerifyDomainClaimOperation) -> Result<Self, ValidationError> {
        let complete = ReturnDomainClaim;
        let config = MutationStepConfig::new(
            "VerifyDomainClaim",
            StepAnnotations::new(
                "verify-domain-claim",
                "Verify domain claim",
                "Verify domain claim from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &VerifyDomainClaimInput| input.clone(),
            BTreeMap::from([(
                "verificationStarted".to_owned(),
                BranchTarget::to(&complete),
            )]),
        );
        Ok(Self {
            action: new_verify_domain_claim_step(config)?,
            complete,
        })
    }
}

impl Flow for VerifyDomainClaimFlow {
    type StartInput = VerifyDomainClaimInput;

    fn flow_type(&self) -> &'static str {
        "RustResendVerifyDomainClaim"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(VerifyDomainClaimFlow::new(client.verify_domain_claim())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, DomainClaim>("verifyDomainClaim", |client| {
        VerifyDomainClaimFlow::new(client.verify_domain_claim())
    })
}
