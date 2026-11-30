// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_basecamp::{
    ResourceActions, Todo, UpdateTodoInput, UpdateTodoOperation, new_update_todo_step,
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
struct ReturnTodo;

impl Step for ReturnTodo {
    type Input = MutationResult<Option<Todo>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdateTodoFlow {
    action: MutationStep<UpdateTodoInput, UpdateTodoOperation>,
    complete: ReturnTodo,
}

impl UpdateTodoFlow {
    fn new(operation: UpdateTodoOperation) -> Result<Self, ValidationError> {
        let complete = ReturnTodo;
        let config = MutationStepConfig::new(
            "UpdateTodo",
            StepAnnotations::new(
                "basecamp-resources",
                "Basecamp resources",
                "Replace all editable to-do fields.",
            ),
            operation,
            ConnectionRef::new("basecamp", CONNECTION_NAME),
            |input: &UpdateTodoInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_update_todo_step(config)?,
            complete,
        })
    }
}

impl Flow for UpdateTodoFlow {
    type StartInput = UpdateTodoInput;

    fn flow_type(&self) -> &'static str {
        "RustBasecampUpdateTodo"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let actions = ResourceActions::from_project(&project, CONNECTION_NAME)?;
    support::serve(UpdateTodoFlow::new(actions.update_todo())?)
}

#[test]
fn apply_resource_change_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("updateTodo-success")?;
    let actions = provider.actions()?;
    let result: Todo = support::run_flow(
        || UpdateTodoFlow::new(actions.update_todo()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
