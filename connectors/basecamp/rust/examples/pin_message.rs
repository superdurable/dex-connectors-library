// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_basecamp::{
    GetMessageInput, MessageActionResult, PinMessageOperation, ResourceActions,
    new_pin_message_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::{collections::BTreeMap, error::Error};

const CONNECTION_NAME: &str = "basecamp";

// dex:group group-id:basecamp-resources group-label:"Basecamp resources"
// dex:explanation text:"Return the acknowledged change to the caller."
struct ReturnMessageActionResult;

impl Step for ReturnMessageActionResult {
    type Input = MutationResult<Option<MessageActionResult>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct PinMessageFlow {
    action: MutationStep<GetMessageInput, PinMessageOperation>,
    complete: ReturnMessageActionResult,
}

impl PinMessageFlow {
    fn new(operation: PinMessageOperation) -> Result<Self, ValidationError> {
        let complete = ReturnMessageActionResult;
        let config = MutationStepConfig::new(
            "PinMessage",
            StepAnnotations::new("basecamp-resources", "Basecamp resources", "Pin a message."),
            operation,
            ConnectionRef::new("basecamp", CONNECTION_NAME),
            |input: &GetMessageInput| input.clone(),
            BTreeMap::from([("pinned".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_pin_message_step(config)?,
            complete,
        })
    }
}

impl Flow for PinMessageFlow {
    type StartInput = GetMessageInput;

    fn flow_type(&self) -> &'static str {
        "RustBasecampPinMessage"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let actions = ResourceActions::from_project(&project, CONNECTION_NAME)?;
    support::serve(PinMessageFlow::new(actions.pin_message())?)
}

#[test]
fn apply_resource_change_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("pinMessage-success")?;
    let actions = provider.actions()?;
    let result: MessageActionResult = support::run_flow(
        || PinMessageFlow::new(actions.pin_message()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
