// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_basecamp::{
    Message, ResourceActions, UpdateMessageInput, UpdateMessageOperation, new_update_message_step,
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
struct ReturnMessage;

impl Step for ReturnMessage {
    type Input = MutationResult<Option<Message>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdateMessageFlow {
    action: MutationStep<UpdateMessageInput, UpdateMessageOperation>,
    complete: ReturnMessage,
}

impl UpdateMessageFlow {
    fn new(operation: UpdateMessageOperation) -> Result<Self, ValidationError> {
        let complete = ReturnMessage;
        let config = MutationStepConfig::new(
            "UpdateMessage",
            StepAnnotations::new(
                "basecamp-resources",
                "Basecamp resources",
                "Replace a message's subject and content.",
            ),
            operation,
            ConnectionRef::new("basecamp", CONNECTION_NAME),
            |input: &UpdateMessageInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_update_message_step(config)?,
            complete,
        })
    }
}

impl Flow for UpdateMessageFlow {
    type StartInput = UpdateMessageInput;

    fn flow_type(&self) -> &'static str {
        "RustBasecampUpdateMessage"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let actions = ResourceActions::from_project(&project, CONNECTION_NAME)?;
    support::serve(UpdateMessageFlow::new(actions.update_message())?)
}

#[test]
fn apply_resource_change_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("updateMessage-success")?;
    let actions = provider.actions()?;
    let result: Message = support::run_flow(
        || UpdateMessageFlow::new(actions.update_message()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
