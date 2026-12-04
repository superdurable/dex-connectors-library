// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_close::{
    Client, DeleteTaskInput, DeleteTaskOperation, DeletedTask, new_delete_task_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "close";

/// Start input for the Close deletion.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct DeleteTaskRequest {
    task_id: String,
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Complete the Flow with the selected Close result."
struct CompleteDeleteTask;

impl Step for CompleteDeleteTask {
    type Input = MutationResult<Option<DeletedTask>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Delete the selected Close task."
struct PrepareDeleteTask {
    deletion: Arc<MutationStep<DeleteTaskInput, DeleteTaskOperation>>,
}
impl Step for PrepareDeleteTask {
    type Input = DeleteTaskRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let deletion_input = DeleteTaskInput {
            task_id: input.task_id,
        };
        Ok(StepDecision::go_to::<
            MutationStep<DeleteTaskInput, DeleteTaskOperation>,
        >(&self.deletion, deletion_input))
    }
}

struct DeleteTaskFlow {
    start: PrepareDeleteTask,
    deletion: Arc<MutationStep<DeleteTaskInput, DeleteTaskOperation>>,
    complete: CompleteDeleteTask,
}

impl DeleteTaskFlow {
    fn new(operation: DeleteTaskOperation) -> Result<Self, ValidationError> {
        let complete = CompleteDeleteTask;
        let config = MutationStepConfig::new(
            "DeleteTask",
            StepAnnotations::new("close", "DeleteTask", "Delete the selected Close task."),
            operation,
            ConnectionRef::new("close", CONNECTION_NAME),
            |input: &DeleteTaskInput| input.clone(),
            BTreeMap::from([("deleted".to_owned(), BranchTarget::to(&complete))]),
        );
        let deletion = Arc::new(new_delete_task_step(config)?);
        Ok(Self {
            start: PrepareDeleteTask {
                deletion: deletion.clone(),
            },
            deletion,
            complete,
        })
    }
}

impl Flow for DeleteTaskFlow {
    type StartInput = DeleteTaskRequest;

    fn flow_type(&self) -> &'static str {
        "RustCloseDeleteTask"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<MutationStep<DeleteTaskInput, DeleteTaskOperation>>(&self.deletion)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DeleteTaskFlow::new(client.delete_task())?)
}

#[test]
fn retries_and_returns_delete_task() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("deleteTask")?;
    let client = provider.client()?;
    let result: DeletedTask = support::read_once(
        || DeleteTaskFlow::new(client.delete_task()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
