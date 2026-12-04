// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_basecamp::{
    CreateMessageInput, CreateMessageOperation, Message, ResourceActions, new_create_message_step,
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

struct CreateMessageFlow {
    action: MutationStep<CreateMessageInput, CreateMessageOperation>,
    complete: ReturnMessage,
}

impl CreateMessageFlow {
    fn new(operation: CreateMessageOperation) -> Result<Self, ValidationError> {
        let complete = ReturnMessage;
        let config = MutationStepConfig::new(
            "CreateMessage",
            StepAnnotations::new(
                "basecamp-resources",
                "Basecamp resources",
                "Create a message as a draft or published post.",
            ),
            operation,
            ConnectionRef::new("basecamp", CONNECTION_NAME),
            |input: &CreateMessageInput| input.clone(),
            BTreeMap::from([("created".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_create_message_step(config)?,
            complete,
        })
    }
}

impl Flow for CreateMessageFlow {
    type StartInput = CreateMessageInput;

    fn flow_type(&self) -> &'static str {
        "RustBasecampCreateMessage"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let actions = ResourceActions::from_project(&project, CONNECTION_NAME)?;
    support::serve(CreateMessageFlow::new(actions.create_message())?)
}

#[test]
fn apply_resource_change_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("createMessage-success")?;
    let actions = provider.actions()?;
    let result: Message = support::run_flow(
        || CreateMessageFlow::new(actions.create_message()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
