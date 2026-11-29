// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_asana::{
    Client, ListTasksInput, ListTasksOperation, ListTasksOutput, new_list_tasks_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "asana";

// dex:group group-id:asana group-label:"Asana"
// dex:explanation text:"Return the listTasks result."
struct ReturnListTasksOutput;

impl Step for ReturnListTasksOutput {
    type Input = QueryResult<Option<ListTasksOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListTasksFlow {
    query: QueryStep<ListTasksInput, ListTasksOperation>,
    complete: ReturnListTasksOutput,
}

impl ListTasksFlow {
    fn new(operation: ListTasksOperation) -> Result<Self, ValidationError> {
        let complete = ReturnListTasksOutput;
        let config = QueryStepConfig::new(
            "ListTasks",
            StepAnnotations::new(
                "asana",
                "Asana",
                "Read one page of tasks in a project or section.",
            ),
            operation,
            ConnectionRef::new("asana", CONNECTION_NAME),
            |input: &ListTasksInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_tasks_step(config)?,
            complete,
        })
    }
}

impl Flow for ListTasksFlow {
    type StartInput = ListTasksInput;

    fn flow_type(&self) -> &'static str {
        "RustAsanaListTasks"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListTasksFlow::new(client.list_tasks())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("listTasks")?;
    let client = fixture.client()?;
    let result: ListTasksOutput = support::read_once(
        || ListTasksFlow::new(client.list_tasks()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
