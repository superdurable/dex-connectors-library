// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_doist_todoist::{
    Client, ReopenTaskInput, ReopenTaskOperation, ReopenedTask, new_reopen_task_step,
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

/// Identifies the Todoist task to reopen.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct ReopenTaskRequest {
    task_id: String,
}

// dex:group group-id:todoist group-label:"Todoist"
// dex:explanation text:"Complete the Flow with the selected Todoist result."
struct CompleteReopenTask;

impl Step for CompleteReopenTask {
    type Input = MutationResult<Option<ReopenedTask>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:todoist group-label:"Todoist"
// dex:explanation text:"Reopen the selected Todoist task."
struct PrepareReopenTask {
    status_change: Arc<MutationStep<ReopenTaskInput, ReopenTaskOperation>>,
}
impl Step for PrepareReopenTask {
    type Input = ReopenTaskRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let status_change_input = ReopenTaskInput {
            task_id: input.task_id,
        };
        Ok(StepDecision::go_to::<
            MutationStep<ReopenTaskInput, ReopenTaskOperation>,
        >(&self.status_change, status_change_input))
    }
}

struct ReopenTaskFlow {
    start: PrepareReopenTask,
    status_change: Arc<MutationStep<ReopenTaskInput, ReopenTaskOperation>>,
    complete: CompleteReopenTask,
}

impl ReopenTaskFlow {
    fn new(operation: ReopenTaskOperation) -> Result<Self, ValidationError> {
        let complete = CompleteReopenTask;
        let config = MutationStepConfig::new(
            "ReopenTask",
            StepAnnotations::new("todoist", "ReopenTask", "Reopen the selected Todoist task."),
            operation,
            ConnectionRef::new("todoist", CONNECTION_NAME),
            |input: &ReopenTaskInput| input.clone(),
            BTreeMap::from([("reopened".to_owned(), BranchTarget::to(&complete))]),
        );
        let status_change = Arc::new(new_reopen_task_step(config)?);
        Ok(Self {
            start: PrepareReopenTask {
                status_change: status_change.clone(),
            },
            status_change,
            complete,
        })
    }
}

impl Flow for ReopenTaskFlow {
    type StartInput = ReopenTaskRequest;

    fn flow_type(&self) -> &'static str {
        "RustTodoistReopenTask"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<MutationStep<ReopenTaskInput, ReopenTaskOperation>>(&self.status_change)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ReopenTaskFlow::new(client.reopen_task())?)
}

#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = Arc::new(support::fixture::RecordedProvider::new(
        "reopenTask-success",
    ));
    let client = fixture.client()?;
    let result: ReopenedTask = support::read_once(
        || ReopenTaskFlow::new(client.reopen_task()),
        serde_json::from_value(fixture.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        fixture.scenario["expected"]["output"]
    );
    assert_eq!(fixture.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
