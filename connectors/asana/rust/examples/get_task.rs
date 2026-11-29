// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_asana::{Client, GetTaskInput, GetTaskOperation, Task, new_get_task_step};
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
// dex:explanation text:"Return the getTask result."
struct ReturnTask;

impl Step for ReturnTask {
    type Input = QueryResult<Option<Task>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetTaskFlow {
    query: QueryStep<GetTaskInput, GetTaskOperation>,
    complete: ReturnTask,
}

impl GetTaskFlow {
    fn new(operation: GetTaskOperation) -> Result<Self, ValidationError> {
        let complete = ReturnTask;
        let config = QueryStepConfig::new(
            "GetTask",
            StepAnnotations::new(
                "asana",
                "Asana",
                "Read a task with its notes, workspace and custom fields.",
            ),
            operation,
            ConnectionRef::new("asana", CONNECTION_NAME),
            |input: &GetTaskInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_task_step(config)?,
            complete,
        })
    }
}

impl Flow for GetTaskFlow {
    type StartInput = GetTaskInput;

    fn flow_type(&self) -> &'static str {
        "RustAsanaGetTask"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetTaskFlow::new(client.get_task())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getTask")?;
    let client = fixture.client()?;
    let result: Task = support::read_once(
        || GetTaskFlow::new(client.get_task()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
