// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_esign::{
    Client, GetSignFlowStatusInput, GetSignFlowStatusOperation, GetSignFlowStatusOutput,
    new_get_sign_flow_status_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "esign";

// dex:group group-id:signing group-label:"Signing"
// dex:explanation text:"Return the signing status."
struct ReturnStatus;

impl Step for ReturnStatus {
    type Input = QueryResult<Option<GetSignFlowStatusOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetSignFlowStatusFlow {
    query: QueryStep<GetSignFlowStatusInput, GetSignFlowStatusOperation>,
    complete: ReturnStatus,
}

impl GetSignFlowStatusFlow {
    fn new(operation: GetSignFlowStatusOperation) -> Result<Self, ValidationError> {
        let complete = ReturnStatus;
        let config = QueryStepConfig::new(
            "GetSignFlowStatus",
            StepAnnotations::new("signing", "Signing", "Read the signing status."),
            operation,
            ConnectionRef::new("esign", CONNECTION_NAME),
            |input: &GetSignFlowStatusInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_sign_flow_status_step(config)?,
            complete,
        })
    }
}

impl Flow for GetSignFlowStatusFlow {
    type StartInput = GetSignFlowStatusInput;

    fn flow_type(&self) -> &'static str {
        "RustESignGetSignFlowStatus"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetSignFlowStatusFlow::new(client.get_sign_flow_status())?)
}

#[test]
fn retries_and_returns_sign_flow_status() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new());
    let client = provider.client()?;
    let result: GetSignFlowStatusOutput = support::read_once(
        || GetSignFlowStatusFlow::new(client.get_sign_flow_status()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
