// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_basecamp::{
    GetTodoListInput, GetTodoListOperation, ResourceQueries, TodoList, new_get_todo_list_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::{collections::BTreeMap, error::Error};

const CONNECTION_NAME: &str = "basecamp";

// dex:group group-id:basecamp-resources group-label:"Basecamp resources"
// dex:explanation text:"Return the selected Basecamp resources to the caller."
struct ReturnTodoList;

impl Step for ReturnTodoList {
    type Input = QueryResult<Option<TodoList>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetTodoListFlow {
    query: QueryStep<GetTodoListInput, GetTodoListOperation>,
    complete: ReturnTodoList,
}

impl GetTodoListFlow {
    fn new(operation: GetTodoListOperation) -> Result<Self, ValidationError> {
        let complete = ReturnTodoList;
        let config = QueryStepConfig::new(
            "GetTodoList",
            StepAnnotations::new(
                "basecamp-resources",
                "Basecamp resources",
                "Read the selected to-do list.",
            ),
            operation,
            ConnectionRef::new("basecamp", CONNECTION_NAME),
            |input: &GetTodoListInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_todo_list_step(config)?,
            complete,
        })
    }
}

impl Flow for GetTodoListFlow {
    type StartInput = GetTodoListInput;

    fn flow_type(&self) -> &'static str {
        "RustBasecampGetTodoList"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let queries = ResourceQueries::from_project(&project, CONNECTION_NAME)?;
    support::serve(GetTodoListFlow::new(queries.get_todo_list())?)
}

#[test]
fn read_resource_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("getTodoList-success")?;
    let queries = provider.client()?;
    let result: TodoList = support::read_once(
        || GetTodoListFlow::new(queries.get_todo_list()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
