// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_basecamp::{
    ListTodoListsInput, ListTodoListsOperation, ResourceQueries, TodoListsPage,
    new_list_todo_lists_step,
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
struct ReturnTodoListsPage;

impl Step for ReturnTodoListsPage {
    type Input = QueryResult<Option<TodoListsPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListTodoListsFlow {
    query: QueryStep<ListTodoListsInput, ListTodoListsOperation>,
    complete: ReturnTodoListsPage,
}

impl ListTodoListsFlow {
    fn new(operation: ListTodoListsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnTodoListsPage;
        let config = QueryStepConfig::new(
            "ListTodoLists",
            StepAnnotations::new(
                "basecamp-resources",
                "Basecamp resources",
                "List the to-do lists in the selected project tool.",
            ),
            operation,
            ConnectionRef::new("basecamp", CONNECTION_NAME),
            |input: &ListTodoListsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_todo_lists_step(config)?,
            complete,
        })
    }
}

impl Flow for ListTodoListsFlow {
    type StartInput = ListTodoListsInput;

    fn flow_type(&self) -> &'static str {
        "RustBasecampListTodoLists"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let queries = ResourceQueries::from_project(&project, CONNECTION_NAME)?;
    support::serve(ListTodoListsFlow::new(queries.list_todo_lists())?)
}

#[test]
fn read_resource_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("listTodoLists-success")?;
    let queries = provider.client()?;
    let result: TodoListsPage = support::read_once(
        || ListTodoListsFlow::new(queries.list_todo_lists()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
