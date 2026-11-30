// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_upyun::{
    Client, GetServiceUsageInput, GetServiceUsageOperation, GetServiceUsageOutput,
    new_get_service_usage_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "upyun";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct UsageRequest {}

// dex:group group-id:upyun group-label:"Upyun"
// dex:explanation text:"Complete the Flow with the selected Upyun result."
struct CompleteGetServiceUsage;

impl Step for CompleteGetServiceUsage {
    type Input = QueryResult<Option<GetServiceUsageOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:upyun group-label:"Upyun"
// dex:explanation text:"Map the caller's selection to the Upyun query."
struct PrepareGetServiceUsage {
    query: Arc<QueryStep<GetServiceUsageInput, GetServiceUsageOperation>>,
}
impl Step for PrepareGetServiceUsage {
    type Input = UsageRequest;
    fn execute(&self, _: &mut Context, _: Self::Input) -> HandlerResult<StepDecision> {
        let filters = GetServiceUsageInput {};
        Ok(StepDecision::go_to::<
            QueryStep<GetServiceUsageInput, GetServiceUsageOperation>,
        >(&self.query, filters))
    }
}

struct GetServiceUsageFlow {
    start: PrepareGetServiceUsage,
    query: Arc<QueryStep<GetServiceUsageInput, GetServiceUsageOperation>>,
    complete: CompleteGetServiceUsage,
}

impl GetServiceUsageFlow {
    fn new(operation: GetServiceUsageOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetServiceUsage;
        let config = QueryStepConfig::new(
            "GetServiceUsage",
            StepAnnotations::new("upyun", "GetServiceUsage", "Read the storage usage."),
            operation,
            ConnectionRef::new("upyun", CONNECTION_NAME),
            |input: &GetServiceUsageInput| input.clone(),
            BTreeMap::from([("read".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_service_usage_step(config)?);
        Ok(Self {
            start: PrepareGetServiceUsage {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetServiceUsageFlow {
    type StartInput = UsageRequest;

    fn flow_type(&self) -> &'static str {
        "RustUpyunGetServiceUsage"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetServiceUsageInput, GetServiceUsageOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetServiceUsageFlow::new(client.get_service_usage())?)
}

#[test]
fn retries_and_returns_get_service_usage() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new());
    let client = provider.client()?;
    let result: GetServiceUsageOutput = support::read_once(
        || GetServiceUsageFlow::new(client.get_service_usage()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
