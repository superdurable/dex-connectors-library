// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_doist_todoist::{
    Client, CloseTaskInput, CloseTaskOperation, ClosedTask, new_close_task_step,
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

/// Identifies the Todoist task to close.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct CloseTaskRequest {
    task_id: String,
}

// dex:group group-id:todoist group-label:"Todoist"
// dex:explanation text:"Complete the Flow with the selected Todoist result."
struct CompleteCloseTask;

impl Step for CompleteCloseTask {
    type Input = MutationResult<Option<ClosedTask>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:todoist group-label:"Todoist"
// dex:explanation text:"Close the selected Todoist task."
struct PrepareCloseTask {
    status_change: Arc<MutationStep<CloseTaskInput, CloseTaskOperation>>,
}
impl Step for PrepareCloseTask {
    type Input = CloseTaskRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let status_change_input = CloseTaskInput {
            task_id: input.task_id,
        };
        Ok(StepDecision::go_to::<
            MutationStep<CloseTaskInput, CloseTaskOperation>,
        >(&self.status_change, status_change_input))
    }
}

struct CloseTaskFlow {
    start: PrepareCloseTask,
    status_change: Arc<MutationStep<CloseTaskInput, CloseTaskOperation>>,
    complete: CompleteCloseTask,
}

impl CloseTaskFlow {
    fn new(operation: CloseTaskOperation) -> Result<Self, ValidationError> {
        let complete = CompleteCloseTask;
        let config = MutationStepConfig::new(
            "CloseTask",
            StepAnnotations::new("todoist", "CloseTask", "Close the selected Todoist task."),
            operation,
            ConnectionRef::new("todoist", CONNECTION_NAME),
            |input: &CloseTaskInput| input.clone(),
            BTreeMap::from([("closed".to_owned(), BranchTarget::to(&complete))]),
        );
        let status_change = Arc::new(new_close_task_step(config)?);
        Ok(Self {
            start: PrepareCloseTask {
                status_change: status_change.clone(),
            },
            status_change,
            complete,
        })
    }
}

impl Flow for CloseTaskFlow {
    type StartInput = CloseTaskRequest;

    fn flow_type(&self) -> &'static str {
        "RustTodoistCloseTask"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<MutationStep<CloseTaskInput, CloseTaskOperation>>(&self.status_change)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CloseTaskFlow::new(client.close_task())?)
}

#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = Arc::new(support::fixture::RecordedProvider::new("closeTask-success"));
    let client = fixture.client()?;
    let result: ClosedTask = support::read_once(
        || CloseTaskFlow::new(client.close_task()),
        serde_json::from_value(fixture.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        fixture.scenario["expected"]["output"]
    );
    assert_eq!(fixture.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
