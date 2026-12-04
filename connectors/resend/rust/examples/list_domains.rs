// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, DomainPage, ListDomainsInput, ListDomainsOperation, new_list_domains_step,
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

// dex:group group-id:list-domains group-label:"List domains"
// dex:explanation text:"Return the DomainPage result."
struct ReturnDomainPage;

impl Step for ReturnDomainPage {
    type Input = QueryResult<Option<DomainPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListDomainsFlow {
    query: QueryStep<ListDomainsInput, ListDomainsOperation>,
    complete: ReturnDomainPage,
}

impl ListDomainsFlow {
    fn new(operation: ListDomainsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnDomainPage;
        let config = QueryStepConfig::new(
            "ListDomains",
            StepAnnotations::new("list-domains", "List domains", "List domains from Resend."),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ListDomainsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_domains_step(config)?,
            complete,
        })
    }
}

impl Flow for ListDomainsFlow {
    type StartInput = ListDomainsInput;

    fn flow_type(&self) -> &'static str {
        "RustResendListDomains"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListDomainsFlow::new(client.list_domains())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, DomainPage>("listDomains", |client| {
        ListDomainsFlow::new(client.list_domains())
    })
}
