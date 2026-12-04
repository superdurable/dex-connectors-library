// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_mailgun::{
    Client, DomainsOutput, ListDomainsInput, ListDomainsOperation, new_list_domains_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "mailgun";

// dex:group group-id:mailgun group-label:"Mailgun"
// dex:explanation text:"Return the Mailgun operation result."
struct ReturnRecord;

impl Step for ReturnRecord {
    type Input = QueryResult<Option<DomainsOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListDomainsFlow {
    query: QueryStep<ListDomainsInput, ListDomainsOperation>,
    complete: ReturnRecord,
}

impl ListDomainsFlow {
    fn new(operation: ListDomainsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnRecord;
        let config = QueryStepConfig::new(
            "ListDomains",
            StepAnnotations::new("mailgun", "Mailgun", "List a page of sending domains."),
            operation,
            ConnectionRef::new("mailgun", CONNECTION_NAME),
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
        "RustMailgunListDomains"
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
fn retries_and_returns_list_domains() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::MailgunApi::start("listDomains-retry-recovery")?;
    let client = provider.client()?;
    let result: DomainsOutput = support::read_once(
        || ListDomainsFlow::new(client.list_domains()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
