// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_close::{
    CallActivity, Client, LogCallInput, LogCallOperation, new_log_call_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "close";

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Return the confirmed Close record."
struct ReturnRecord;

impl Step for ReturnRecord {
    type Input = MutationResult<Option<CallActivity>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct LogCallFlow {
    write: MutationStep<LogCallInput, LogCallOperation>,
    complete: ReturnRecord,
}

impl LogCallFlow {
    fn new(operation: LogCallOperation) -> Result<Self, ValidationError> {
        let complete = ReturnRecord;
        let config = MutationStepConfig::new(
            "LogCall",
            StepAnnotations::new("close", "Close", "Log a Close call."),
            operation,
            ConnectionRef::new("close", CONNECTION_NAME),
            |input: &LogCallInput| input.clone(),
            BTreeMap::from([("logged".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            write: new_log_call_step(config)?,
            complete,
        })
    }
}

impl Flow for LogCallFlow {
    type StartInput = LogCallInput;

    fn flow_type(&self) -> &'static str {
        "RustCloseLogCall"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.write).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(LogCallFlow::new(client.log_call())?)
}

#[test]
fn retries_and_returns_log_call() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("logCall")?;
    let client = provider.client()?;
    let result: CallActivity = support::read_once(
        || LogCallFlow::new(client.log_call()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
