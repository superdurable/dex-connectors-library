// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_basecamp::{
    ListTodosInput, ListTodosOperation, ResourceQueries, TodosPage, new_list_todos_step,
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
struct ReturnTodosPage;

impl Step for ReturnTodosPage {
    type Input = QueryResult<Option<TodosPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListTodosFlow {
    query: QueryStep<ListTodosInput, ListTodosOperation>,
    complete: ReturnTodosPage,
}

impl ListTodosFlow {
    fn new(operation: ListTodosOperation) -> Result<Self, ValidationError> {
        let complete = ReturnTodosPage;
        let config = QueryStepConfig::new(
            "ListTodos",
            StepAnnotations::new(
                "basecamp-resources",
                "Basecamp resources",
                "List pending to-dos in the selected list.",
            ),
            operation,
            ConnectionRef::new("basecamp", CONNECTION_NAME),
            |input: &ListTodosInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_todos_step(config)?,
            complete,
        })
    }
}

impl Flow for ListTodosFlow {
    type StartInput = ListTodosInput;

    fn flow_type(&self) -> &'static str {
        "RustBasecampListTodos"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let queries = ResourceQueries::from_project(&project, CONNECTION_NAME)?;
    support::serve(ListTodosFlow::new(queries.list_todos())?)
}

#[test]
fn read_resource_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("listTodos-success")?;
    let queries = provider.client()?;
    let result: TodosPage = support::read_once(
        || ListTodosFlow::new(queries.list_todos()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
