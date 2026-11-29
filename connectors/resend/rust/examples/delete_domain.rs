// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, DeleteDomainInput, DeleteDomainOperation, DeletedDomain, new_delete_domain_step,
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

// dex:group group-id:delete-domain group-label:"Delete domain"
// dex:explanation text:"Return the DeletedDomain result."
struct ReturnDeletedDomain;

impl Step for ReturnDeletedDomain {
    type Input = MutationResult<Option<DeletedDomain>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct DeleteDomainFlow {
    deletion: MutationStep<DeleteDomainInput, DeleteDomainOperation>,
    complete: ReturnDeletedDomain,
}

impl DeleteDomainFlow {
    fn new(operation: DeleteDomainOperation) -> Result<Self, ValidationError> {
        let complete = ReturnDeletedDomain;
        let config = MutationStepConfig::new(
            "DeleteDomain",
            StepAnnotations::new(
                "delete-domain",
                "Delete domain",
                "Delete domain from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &DeleteDomainInput| input.clone(),
            BTreeMap::from([("deleted".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            deletion: new_delete_domain_step(config)?,
            complete,
        })
    }
}

impl Flow for DeleteDomainFlow {
    type StartInput = DeleteDomainInput;

    fn flow_type(&self) -> &'static str {
        "RustResendDeleteDomain"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.deletion).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DeleteDomainFlow::new(client.delete_domain())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, DeletedDomain>("deleteDomain", |client| {
        DeleteDomainFlow::new(client.delete_domain())
    })
}
