// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_basecamp::{
    ResourceActions, TodoList, UpdateTodoListInput, UpdateTodoListOperation,
    new_update_todo_list_step,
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
struct ReturnTodoList;

impl Step for ReturnTodoList {
    type Input = MutationResult<Option<TodoList>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdateTodoListFlow {
    action: MutationStep<UpdateTodoListInput, UpdateTodoListOperation>,
    complete: ReturnTodoList,
}

impl UpdateTodoListFlow {
    fn new(operation: UpdateTodoListOperation) -> Result<Self, ValidationError> {
        let complete = ReturnTodoList;
        let config = MutationStepConfig::new(
            "UpdateTodoList",
            StepAnnotations::new(
                "basecamp-resources",
                "Basecamp resources",
                "Replace a to-do list's name and description.",
            ),
            operation,
            ConnectionRef::new("basecamp", CONNECTION_NAME),
            |input: &UpdateTodoListInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_update_todo_list_step(config)?,
            complete,
        })
    }
}

impl Flow for UpdateTodoListFlow {
    type StartInput = UpdateTodoListInput;

    fn flow_type(&self) -> &'static str {
        "RustBasecampUpdateTodoList"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let actions = ResourceActions::from_project(&project, CONNECTION_NAME)?;
    support::serve(UpdateTodoListFlow::new(actions.update_todo_list())?)
}

#[test]
fn apply_resource_change_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("updateTodoList-success")?;
    let actions = provider.actions()?;
    let result: TodoList = support::run_flow(
        || UpdateTodoListFlow::new(actions.update_todo_list()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
