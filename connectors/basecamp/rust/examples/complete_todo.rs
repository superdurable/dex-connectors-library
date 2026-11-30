// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_basecamp::{
    CompleteTodoOperation, GetTodoInput, ResourceActions, TodoActionResult, new_complete_todo_step,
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
struct ReturnTodoActionResult;

impl Step for ReturnTodoActionResult {
    type Input = MutationResult<Option<TodoActionResult>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CompleteTodoFlow {
    action: MutationStep<GetTodoInput, CompleteTodoOperation>,
    complete: ReturnTodoActionResult,
}

impl CompleteTodoFlow {
    fn new(operation: CompleteTodoOperation) -> Result<Self, ValidationError> {
        let complete = ReturnTodoActionResult;
        let config = MutationStepConfig::new(
            "CompleteTodo",
            StepAnnotations::new(
                "basecamp-resources",
                "Basecamp resources",
                "Mark a to-do complete.",
            ),
            operation,
            ConnectionRef::new("basecamp", CONNECTION_NAME),
            |input: &GetTodoInput| input.clone(),
            BTreeMap::from([("completed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_complete_todo_step(config)?,
            complete,
        })
    }
}

impl Flow for CompleteTodoFlow {
    type StartInput = GetTodoInput;

    fn flow_type(&self) -> &'static str {
        "RustBasecampCompleteTodo"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let actions = ResourceActions::from_project(&project, CONNECTION_NAME)?;
    support::serve(CompleteTodoFlow::new(actions.complete_todo())?)
}

#[test]
fn apply_resource_change_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("completeTodo-success")?;
    let actions = provider.actions()?;
    let result: TodoActionResult = support::run_flow(
        || CompleteTodoFlow::new(actions.complete_todo()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
