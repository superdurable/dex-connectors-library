// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_rongcloud::{
    CheckUserOnlineInput, CheckUserOnlineOperation, CheckUserOnlineOutput, Client,
    new_check_user_online_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "rongcloud";

// dex:group group-id:presence group-label:"Presence"
// dex:explanation text:"Return the online status."
struct ReturnStatus;

impl Step for ReturnStatus {
    type Input = QueryResult<Option<CheckUserOnlineOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CheckUserOnlineFlow {
    query: QueryStep<CheckUserOnlineInput, CheckUserOnlineOperation>,
    complete: ReturnStatus,
}

impl CheckUserOnlineFlow {
    fn new(operation: CheckUserOnlineOperation) -> Result<Self, ValidationError> {
        let complete = ReturnStatus;
        let config = QueryStepConfig::new(
            "CheckUserOnline",
            StepAnnotations::new("presence", "Presence", "Read the online status."),
            operation,
            ConnectionRef::new("rongcloud", CONNECTION_NAME),
            |input: &CheckUserOnlineInput| input.clone(),
            BTreeMap::from([("checked".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_check_user_online_step(config)?,
            complete,
        })
    }
}

impl Flow for CheckUserOnlineFlow {
    type StartInput = CheckUserOnlineInput;

    fn flow_type(&self) -> &'static str {
        "RustRongCloudCheckUserOnline"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CheckUserOnlineFlow::new(client.check_user_online())?)
}

#[test]
fn retries_and_returns_online_status() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new());
    let client = provider.client()?;
    let result: CheckUserOnlineOutput = support::read_once(
        || CheckUserOnlineFlow::new(client.check_user_online()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
