// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, DomainClaim, GetDomainClaimInput, GetDomainClaimOperation, new_get_domain_claim_step,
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

// dex:group group-id:get-domain-claim group-label:"Get domain claim"
// dex:explanation text:"Return the DomainClaim result."
struct ReturnDomainClaim;

impl Step for ReturnDomainClaim {
    type Input = QueryResult<Option<DomainClaim>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetDomainClaimFlow {
    query: QueryStep<GetDomainClaimInput, GetDomainClaimOperation>,
    complete: ReturnDomainClaim,
}

impl GetDomainClaimFlow {
    fn new(operation: GetDomainClaimOperation) -> Result<Self, ValidationError> {
        let complete = ReturnDomainClaim;
        let config = QueryStepConfig::new(
            "GetDomainClaim",
            StepAnnotations::new(
                "get-domain-claim",
                "Get domain claim",
                "Get domain claim from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &GetDomainClaimInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_domain_claim_step(config)?,
            complete,
        })
    }
}

impl Flow for GetDomainClaimFlow {
    type StartInput = GetDomainClaimInput;

    fn flow_type(&self) -> &'static str {
        "RustResendGetDomainClaim"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetDomainClaimFlow::new(client.get_domain_claim())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, DomainClaim>("getDomainClaim", |client| {
        GetDomainClaimFlow::new(client.get_domain_claim())
    })
}
