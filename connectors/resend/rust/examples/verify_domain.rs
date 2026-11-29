// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, DomainReference, VerifyDomainInput, VerifyDomainOperation, new_verify_domain_step,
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

// dex:group group-id:verify-domain group-label:"Verify domain"
// dex:explanation text:"Return the DomainReference result."
struct ReturnDomainReference;

impl Step for ReturnDomainReference {
    type Input = MutationResult<Option<DomainReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct VerifyDomainFlow {
    action: MutationStep<VerifyDomainInput, VerifyDomainOperation>,
    complete: ReturnDomainReference,
}

impl VerifyDomainFlow {
    fn new(operation: VerifyDomainOperation) -> Result<Self, ValidationError> {
        let complete = ReturnDomainReference;
        let config = MutationStepConfig::new(
            "VerifyDomain",
            StepAnnotations::new(
                "verify-domain",
                "Verify domain",
                "Verify domain from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &VerifyDomainInput| input.clone(),
            BTreeMap::from([(
                "verificationStarted".to_owned(),
                BranchTarget::to(&complete),
            )]),
        );
        Ok(Self {
            action: new_verify_domain_step(config)?,
            complete,
        })
    }
}

impl Flow for VerifyDomainFlow {
    type StartInput = VerifyDomainInput;

    fn flow_type(&self) -> &'static str {
        "RustResendVerifyDomain"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(VerifyDomainFlow::new(client.verify_domain())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, DomainReference>("verifyDomain", |client| {
        VerifyDomainFlow::new(client.verify_domain())
    })
}
