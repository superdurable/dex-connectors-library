// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, Domain, GetDomainInput, GetDomainOperation, new_get_domain_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "resend";

// dex:group group-id:get-domain group-label:"Read domain"
// dex:explanation text:"Return the Domain result."
struct ReturnDomain;

impl Step for ReturnDomain {
    type Input = QueryResult<Option<Domain>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetDomainFlow {
    query: QueryStep<GetDomainInput, GetDomainOperation>,
    complete: ReturnDomain,
}

impl GetDomainFlow {
    fn new(operation: GetDomainOperation) -> Result<Self, ValidationError> {
        let complete = ReturnDomain;
        let config = QueryStepConfig::new(
            "GetDomain",
            StepAnnotations::new("get-domain", "Read domain", "Read one domain from Resend."),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &GetDomainInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_domain_step(config)?,
            complete,
        })
    }
}

impl Flow for GetDomainFlow {
    type StartInput = GetDomainInput;

    fn flow_type(&self) -> &'static str {
        "RustResendGetDomain"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetDomainFlow::new(client.get_domain())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, Domain>("getDomain", |client| {
        GetDomainFlow::new(client.get_domain())
    })
}
