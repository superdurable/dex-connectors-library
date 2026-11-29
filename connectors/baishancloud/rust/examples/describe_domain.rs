// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_baishancloud::{
    Client, DescribeDomainInput, DescribeDomainOperation, DomainDetail, new_describe_domain_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "baishancloud";

// dex:group group-id:domains group-label:"Domains"
// dex:explanation text:"Return the domain detail."
struct ReturnDomain;

impl Step for ReturnDomain {
    type Input = QueryResult<Option<DomainDetail>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct DescribeDomainFlow {
    query: QueryStep<DescribeDomainInput, DescribeDomainOperation>,
    complete: ReturnDomain,
}

impl DescribeDomainFlow {
    fn new(operation: DescribeDomainOperation) -> Result<Self, ValidationError> {
        let complete = ReturnDomain;
        let config = QueryStepConfig::new(
            "DescribeDomain",
            StepAnnotations::new("domains", "Domains", "Read the domain detail."),
            operation,
            ConnectionRef::new("baishancloud", CONNECTION_NAME),
            |input: &DescribeDomainInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_describe_domain_step(config)?,
            complete,
        })
    }
}

impl Flow for DescribeDomainFlow {
    type StartInput = DescribeDomainInput;

    fn flow_type(&self) -> &'static str {
        "RustBaishanCloudDescribeDomain"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DescribeDomainFlow::new(client.describe_domain())?)
}

#[test]
fn retries_and_returns_domain_detail() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new());
    let client = provider.client()?;
    let result: DomainDetail = support::read_once(
        || DescribeDomainFlow::new(client.describe_domain()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
