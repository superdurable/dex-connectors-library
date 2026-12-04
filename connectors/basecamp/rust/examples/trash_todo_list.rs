// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_basecamp::{
    GetTodoListInput, ResourceActions, TodoListActionResult, TrashTodoListOperation,
    new_trash_todo_list_step,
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
struct ReturnTodoListActionResult;

impl Step for ReturnTodoListActionResult {
    type Input = MutationResult<Option<TodoListActionResult>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct TrashTodoListFlow {
    action: MutationStep<GetTodoListInput, TrashTodoListOperation>,
    complete: ReturnTodoListActionResult,
}

impl TrashTodoListFlow {
    fn new(operation: TrashTodoListOperation) -> Result<Self, ValidationError> {
        let complete = ReturnTodoListActionResult;
        let config = MutationStepConfig::new(
            "TrashTodoList",
            StepAnnotations::new(
                "basecamp-resources",
                "Basecamp resources",
                "Trash a to-do list recording.",
            ),
            operation,
            ConnectionRef::new("basecamp", CONNECTION_NAME),
            |input: &GetTodoListInput| input.clone(),
            BTreeMap::from([("trashed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_trash_todo_list_step(config)?,
            complete,
        })
    }
}

impl Flow for TrashTodoListFlow {
    type StartInput = GetTodoListInput;

    fn flow_type(&self) -> &'static str {
        "RustBasecampTrashTodoList"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let actions = ResourceActions::from_project(&project, CONNECTION_NAME)?;
    support::serve(TrashTodoListFlow::new(actions.trash_todo_list())?)
}

#[test]
fn apply_resource_change_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("trashTodoList-success")?;
    let actions = provider.actions()?;
    let result: TodoListActionResult = support::run_flow(
        || TrashTodoListFlow::new(actions.trash_todo_list()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
