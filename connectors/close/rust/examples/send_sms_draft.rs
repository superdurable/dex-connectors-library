// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_close::{
    Client, SMSActivity, SendSMSDraftInput, SendSMSDraftOperation, new_send_sms_draft_step,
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
    type Input = MutationResult<Option<SMSActivity>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct SendSMSDraftFlow {
    write: MutationStep<SendSMSDraftInput, SendSMSDraftOperation>,
    complete: ReturnRecord,
}

impl SendSMSDraftFlow {
    fn new(operation: SendSMSDraftOperation) -> Result<Self, ValidationError> {
        let complete = ReturnRecord;
        let config = MutationStepConfig::new(
            "SendSMSDraft",
            StepAnnotations::new("close", "Close", "Send the selected Close SMS draft."),
            operation,
            ConnectionRef::new("close", CONNECTION_NAME),
            |input: &SendSMSDraftInput| input.clone(),
            BTreeMap::from([("sent".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            write: new_send_sms_draft_step(config)?,
            complete,
        })
    }
}

impl Flow for SendSMSDraftFlow {
    type StartInput = SendSMSDraftInput;

    fn flow_type(&self) -> &'static str {
        "RustCloseSendSMSDraft"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.write).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SendSMSDraftFlow::new(client.send_sms_draft())?)
}

#[test]
fn retries_and_returns_send_sms_draft() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("sendSMSDraft")?;
    let client = provider.client()?;
    let result: SMSActivity = support::read_once(
        || SendSMSDraftFlow::new(client.send_sms_draft()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
