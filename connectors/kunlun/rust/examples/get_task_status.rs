// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_kunlun::{
    Client, GetTaskStatusInput, GetTaskStatusOperation, GetTaskStatusOutput,
    new_get_task_status_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "kunlun";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct TaskStatusRequest {
    task_id: String,
}

// dex:group group-id:get-task-status group-label:"GetTaskStatus"
// dex:explanation text:"Complete the Flow with the selected Mureka result."
struct CompleteGetTaskStatus;

impl Step for CompleteGetTaskStatus {
    type Input = QueryResult<Option<GetTaskStatusOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:kunlun group-label:"Mureka"
// dex:explanation text:"Map the caller's selection to the Mureka query."
struct PrepareGetTaskStatus {
    query: Arc<QueryStep<GetTaskStatusInput, GetTaskStatusOperation>>,
}
impl Step for PrepareGetTaskStatus {
    type Input = TaskStatusRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = GetTaskStatusInput {
            task_id: request.task_id,
        };
        Ok(StepDecision::go_to::<
            QueryStep<GetTaskStatusInput, GetTaskStatusOperation>,
        >(&self.query, filters))
    }
}

struct GetTaskStatusFlow {
    start: PrepareGetTaskStatus,
    query: Arc<QueryStep<GetTaskStatusInput, GetTaskStatusOperation>>,
    complete: CompleteGetTaskStatus,
}

impl GetTaskStatusFlow {
    fn new(operation: GetTaskStatusOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetTaskStatus;
        let config = QueryStepConfig::new(
            "GetTaskStatus",
            StepAnnotations::new(
                "get-task-status",
                "GetTaskStatus",
                "Read the status of an existing generation task.",
            ),
            operation,
            ConnectionRef::new("kunlun", CONNECTION_NAME),
            |input: &GetTaskStatusInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_task_status_step(config)?);
        Ok(Self {
            start: PrepareGetTaskStatus {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetTaskStatusFlow {
    type StartInput = TaskStatusRequest;

    fn flow_type(&self) -> &'static str {
        "RustMurekaGetTaskStatus"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetTaskStatusInput, GetTaskStatusOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetTaskStatusFlow::new(client.get_task_status())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getTaskStatus")?;
    let client = fixture.client()?;
    let result: GetTaskStatusOutput = support::read_once(
        || GetTaskStatusFlow::new(client.get_task_status()),
        TaskStatusRequest {
            task_id: "task-123".into(),
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
