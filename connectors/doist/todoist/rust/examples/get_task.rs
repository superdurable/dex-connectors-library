// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_doist_todoist::{
    Client, GetTaskInput, GetTaskOperation, Task, new_get_task_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "todoist";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct GetTaskRequest {
    task_id: String,
}

// dex:group group-id:get-task group-label:"GetTask"
// dex:explanation text:"Complete the Flow with the selected Todoist result."
struct CompleteGetTask;

impl Step for CompleteGetTask {
    type Input = QueryResult<Option<Task>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:todoist group-label:"Todoist"
// dex:explanation text:"Map the caller's selection to the Todoist query."
struct PrepareGetTask {
    query: Arc<QueryStep<GetTaskInput, GetTaskOperation>>,
}
impl Step for PrepareGetTask {
    type Input = GetTaskRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let filters = GetTaskInput {
            task_id: input.task_id,
        };
        Ok(StepDecision::go_to::<
            QueryStep<GetTaskInput, GetTaskOperation>,
        >(&self.query, filters))
    }
}

struct GetTaskFlow {
    start: PrepareGetTask,
    query: Arc<QueryStep<GetTaskInput, GetTaskOperation>>,
    complete: CompleteGetTask,
}

impl GetTaskFlow {
    fn new(operation: GetTaskOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetTask;
        let config = QueryStepConfig::new(
            "GetTask",
            StepAnnotations::new("get-task", "GetTask", "Read the selected Todoist task."),
            operation,
            ConnectionRef::new("todoist", CONNECTION_NAME),
            |input: &GetTaskInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_task_step(config)?);
        Ok(Self {
            start: PrepareGetTask {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetTaskFlow {
    type StartInput = GetTaskRequest;

    fn flow_type(&self) -> &'static str {
        "RustTodoistGetTask"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetTaskInput, GetTaskOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetTaskFlow::new(client.get_task())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = Arc::new(support::fixture::RecordedProvider::new("getTask-success"));
    let client = fixture.client()?;
    let result: Task = support::read_once(
        || GetTaskFlow::new(client.get_task()),
        serde_json::from_value(fixture.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        fixture.scenario["expected"]["output"]
    );
    assert_eq!(fixture.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
