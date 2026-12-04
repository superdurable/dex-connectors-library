// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_xingyapi::{
    Client, GetInstanceOnlineStatusInput, GetInstanceOnlineStatusOperation,
    GetInstanceOnlineStatusOutput, new_get_instance_online_status_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "xingyapi";

// dex:group group-id:instances group-label:"Instances"
// dex:explanation text:"Return the instance status."
struct ReturnStatus;

impl Step for ReturnStatus {
    type Input = QueryResult<Option<GetInstanceOnlineStatusOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetInstanceOnlineStatusFlow {
    query: QueryStep<GetInstanceOnlineStatusInput, GetInstanceOnlineStatusOperation>,
    complete: ReturnStatus,
}

impl GetInstanceOnlineStatusFlow {
    fn new(operation: GetInstanceOnlineStatusOperation) -> Result<Self, ValidationError> {
        let complete = ReturnStatus;
        let config = QueryStepConfig::new(
            "GetInstanceOnlineStatus",
            StepAnnotations::new("instances", "Instances", "Read the instance status."),
            operation,
            ConnectionRef::new("xingyapi", CONNECTION_NAME),
            |input: &GetInstanceOnlineStatusInput| input.clone(),
            BTreeMap::from([("checked".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_instance_online_status_step(config)?,
            complete,
        })
    }
}

impl Flow for GetInstanceOnlineStatusFlow {
    type StartInput = GetInstanceOnlineStatusInput;

    fn flow_type(&self) -> &'static str {
        "RustXingyAPIGetInstanceOnlineStatus"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetInstanceOnlineStatusFlow::new(
        client.get_instance_online_status(),
    )?)
}

#[test]
fn retries_and_returns_instance_status() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new());
    let client = provider.client()?;
    let result: GetInstanceOnlineStatusOutput = support::read_once(
        || GetInstanceOnlineStatusFlow::new(client.get_instance_online_status()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
