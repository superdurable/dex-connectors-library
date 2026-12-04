// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, DomainReference, UpdateDomainInput, UpdateDomainOperation, new_update_domain_step,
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

// dex:group group-id:update-domain group-label:"Update domain"
// dex:explanation text:"Return the DomainReference result."
struct ReturnDomainReference;

impl Step for ReturnDomainReference {
    type Input = MutationResult<Option<DomainReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdateDomainFlow {
    action: MutationStep<UpdateDomainInput, UpdateDomainOperation>,
    complete: ReturnDomainReference,
}

impl UpdateDomainFlow {
    fn new(operation: UpdateDomainOperation) -> Result<Self, ValidationError> {
        let complete = ReturnDomainReference;
        let config = MutationStepConfig::new(
            "UpdateDomain",
            StepAnnotations::new("update-domain", "Update domain", "Update domain in Resend."),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &UpdateDomainInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_update_domain_step(config)?,
            complete,
        })
    }
}

impl Flow for UpdateDomainFlow {
    type StartInput = UpdateDomainInput;

    fn flow_type(&self) -> &'static str {
        "RustResendUpdateDomain"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdateDomainFlow::new(client.update_domain())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, DomainReference>("updateDomain", |client| {
        UpdateDomainFlow::new(client.update_domain())
    })
}
