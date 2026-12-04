// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_basecamp::{
    GetMessageInput, MessageActionResult, ResourceActions, TrashMessageOperation,
    new_trash_message_step,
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

struct TrashMessageFlow {
    action: MutationStep<GetMessageInput, TrashMessageOperation>,
    complete: ReturnMessageActionResult,
}

impl TrashMessageFlow {
    fn new(operation: TrashMessageOperation) -> Result<Self, ValidationError> {
        let complete = ReturnMessageActionResult;
        let config = MutationStepConfig::new(
            "TrashMessage",
            StepAnnotations::new(
                "basecamp-resources",
                "Basecamp resources",
                "Trash a message recording.",
            ),
            operation,
            ConnectionRef::new("basecamp", CONNECTION_NAME),
            |input: &GetMessageInput| input.clone(),
            BTreeMap::from([("trashed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_trash_message_step(config)?,
            complete,
        })
    }
}

impl Flow for TrashMessageFlow {
    type StartInput = GetMessageInput;

    fn flow_type(&self) -> &'static str {
        "RustBasecampTrashMessage"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let actions = ResourceActions::from_project(&project, CONNECTION_NAME)?;
    support::serve(TrashMessageFlow::new(actions.trash_message())?)
}

#[test]
fn apply_resource_change_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("trashMessage-success")?;
    let actions = provider.actions()?;
    let result: MessageActionResult = support::run_flow(
        || TrashMessageFlow::new(actions.trash_message()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
