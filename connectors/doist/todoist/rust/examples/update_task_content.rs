// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_doist_todoist::{
    Client, Task, UpdateTaskContentInput, UpdateTaskContentOperation, new_update_task_content_step,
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

/// Start input for the Todoist replacement.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct UpdateTaskContentRequest {
    task_id: String,
    content: Option<String>,
    description: Option<String>,
}

// dex:group group-id:todoist group-label:"Todoist"
// dex:explanation text:"Complete the Flow with the selected Todoist result."
struct CompleteUpdateTaskContent;

impl Step for CompleteUpdateTaskContent {
    type Input = MutationResult<Option<Task>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:todoist group-label:"Todoist"
// dex:explanation text:"Replace the specified fields on the selected Todoist task."
struct PrepareUpdateTaskContent {
    replacement: Arc<MutationStep<UpdateTaskContentInput, UpdateTaskContentOperation>>,
}
impl Step for PrepareUpdateTaskContent {
    type Input = UpdateTaskContentRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let replacement_input = UpdateTaskContentInput {
            task_id: input.task_id,
            content: input.content,
            description: input.description,
        };
        Ok(StepDecision::go_to::<
            MutationStep<UpdateTaskContentInput, UpdateTaskContentOperation>,
        >(&self.replacement, replacement_input))
    }
}

struct UpdateTaskContentFlow {
    start: PrepareUpdateTaskContent,
    replacement: Arc<MutationStep<UpdateTaskContentInput, UpdateTaskContentOperation>>,
    complete: CompleteUpdateTaskContent,
}

impl UpdateTaskContentFlow {
    fn new(operation: UpdateTaskContentOperation) -> Result<Self, ValidationError> {
        let complete = CompleteUpdateTaskContent;
        let config = MutationStepConfig::new(
            "UpdateTaskContent",
            StepAnnotations::new(
                "todoist",
                "UpdateTaskContent",
                "Replace the specified fields on the selected Todoist task.",
            ),
            operation,
            ConnectionRef::new("todoist", CONNECTION_NAME),
            |input: &UpdateTaskContentInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        let replacement = Arc::new(new_update_task_content_step(config)?);
        Ok(Self {
            start: PrepareUpdateTaskContent {
                replacement: replacement.clone(),
            },
            replacement,
            complete,
        })
    }
}

impl Flow for UpdateTaskContentFlow {
    type StartInput = UpdateTaskContentRequest;

    fn flow_type(&self) -> &'static str {
        "RustTodoistUpdateTaskContent"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<MutationStep<UpdateTaskContentInput, UpdateTaskContentOperation>>(
                &self.replacement,
            )
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdateTaskContentFlow::new(client.update_task_content())?)
}

#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = Arc::new(support::fixture::RecordedProvider::new(
        "updateTaskContent-readback-confirmed",
    ));
    let client = fixture.client()?;
    let result: Task = support::read_once(
        || UpdateTaskContentFlow::new(client.update_task_content()),
        serde_json::from_value(fixture.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        fixture.scenario["expected"]["output"]
    );
    assert_eq!(fixture.calls.load(std::sync::atomic::Ordering::SeqCst), 3);
    Ok(())
}
