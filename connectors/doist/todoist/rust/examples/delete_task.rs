// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_doist_todoist::{
    Client, DeleteTaskInput, DeleteTaskOperation, DeleteTaskOutcome, new_delete_task_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "todoist";

/// Start input for the Todoist deletion.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct DeleteTaskRequest {
    task_id: String,
}

// dex:group group-id:todoist group-label:"Todoist"
// dex:explanation text:"Complete the Flow with the selected Todoist result."
struct CompleteDeleteTask;

impl Step for CompleteDeleteTask {
    type Input = MutationResult<Option<DeleteTaskOutcome>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:todoist group-label:"Todoist"
// dex:explanation text:"Delete the selected Todoist task."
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
            StepAnnotations::new("todoist", "DeleteTask", "Delete the selected Todoist task."),
            operation,
            ConnectionRef::new("todoist", CONNECTION_NAME),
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
        "RustTodoistDeleteTask"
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
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = Arc::new(support::fixture::RecordedProvider::new(
        "deleteTask-success",
    ));
    let client = fixture.client()?;
    let result: DeleteTaskOutcome = support::read_once(
        || DeleteTaskFlow::new(client.delete_task()),
        serde_json::from_value(fixture.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        fixture.scenario["expected"]["output"]
    );
    assert_eq!(fixture.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
