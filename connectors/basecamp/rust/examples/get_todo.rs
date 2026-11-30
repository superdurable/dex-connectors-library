// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_basecamp::{
    GetTodoInput, GetTodoOperation, ResourceQueries, Todo, new_get_todo_step,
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
struct ReturnTodo;

impl Step for ReturnTodo {
    type Input = QueryResult<Option<Todo>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetTodoFlow {
    query: QueryStep<GetTodoInput, GetTodoOperation>,
    complete: ReturnTodo,
}

impl GetTodoFlow {
    fn new(operation: GetTodoOperation) -> Result<Self, ValidationError> {
        let complete = ReturnTodo;
        let config = QueryStepConfig::new(
            "GetTodo",
            StepAnnotations::new(
                "basecamp-resources",
                "Basecamp resources",
                "Read a to-do and its people and dates.",
            ),
            operation,
            ConnectionRef::new("basecamp", CONNECTION_NAME),
            |input: &GetTodoInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_todo_step(config)?,
            complete,
        })
    }
}

impl Flow for GetTodoFlow {
    type StartInput = GetTodoInput;

    fn flow_type(&self) -> &'static str {
        "RustBasecampGetTodo"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let queries = ResourceQueries::from_project(&project, CONNECTION_NAME)?;
    support::serve(GetTodoFlow::new(queries.get_todo())?)
}

#[test]
fn read_resource_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("getTodo-success")?;
    let queries = provider.client()?;
    let result: Todo = support::read_once(
        || GetTodoFlow::new(queries.get_todo()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
