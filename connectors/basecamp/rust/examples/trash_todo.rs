// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_basecamp::{
    GetTodoInput, ResourceActions, TodoActionResult, TrashTodoOperation, new_trash_todo_step,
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

struct TrashTodoFlow {
    action: MutationStep<GetTodoInput, TrashTodoOperation>,
    complete: ReturnTodoActionResult,
}

impl TrashTodoFlow {
    fn new(operation: TrashTodoOperation) -> Result<Self, ValidationError> {
        let complete = ReturnTodoActionResult;
        let config = MutationStepConfig::new(
            "TrashTodo",
            StepAnnotations::new(
                "basecamp-resources",
                "Basecamp resources",
                "Trash a to-do recording.",
            ),
            operation,
            ConnectionRef::new("basecamp", CONNECTION_NAME),
            |input: &GetTodoInput| input.clone(),
            BTreeMap::from([("trashed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_trash_todo_step(config)?,
            complete,
        })
    }
}

impl Flow for TrashTodoFlow {
    type StartInput = GetTodoInput;

    fn flow_type(&self) -> &'static str {
        "RustBasecampTrashTodo"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let actions = ResourceActions::from_project(&project, CONNECTION_NAME)?;
    support::serve(TrashTodoFlow::new(actions.trash_todo())?)
}

#[test]
fn apply_resource_change_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("trashTodo-success")?;
    let actions = provider.actions()?;
    let result: TodoActionResult = support::run_flow(
        || TrashTodoFlow::new(actions.trash_todo()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
