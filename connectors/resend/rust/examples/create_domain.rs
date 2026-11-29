// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, CreateDomainInput, CreateDomainOperation, DomainReference, new_create_domain_step,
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

// dex:group group-id:create-domain group-label:"Create domain"
// dex:explanation text:"Return the DomainReference result."
struct ReturnDomainReference;

impl Step for ReturnDomainReference {
    type Input = MutationResult<Option<DomainReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CreateDomainFlow {
    action: MutationStep<CreateDomainInput, CreateDomainOperation>,
    complete: ReturnDomainReference,
}

impl CreateDomainFlow {
    fn new(operation: CreateDomainOperation) -> Result<Self, ValidationError> {
        let complete = ReturnDomainReference;
        let config = MutationStepConfig::new(
            "CreateDomain",
            StepAnnotations::new("create-domain", "Create domain", "Create domain in Resend."),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &CreateDomainInput| input.clone(),
            BTreeMap::from([("created".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_create_domain_step(config)?,
            complete,
        })
    }
}

impl Flow for CreateDomainFlow {
    type StartInput = CreateDomainInput;

    fn flow_type(&self) -> &'static str {
        "RustResendCreateDomain"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreateDomainFlow::new(client.create_domain())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, DomainReference>("createDomain", |client| {
        CreateDomainFlow::new(client.create_domain())
    })
}
