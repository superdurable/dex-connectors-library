// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_doist_todoist::{
    Client, CreateTaskInput, CreateTaskOperation, Task, new_create_task_step,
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

/// Fields supplied when starting the task creation Flow.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct CreateTaskRequest {
    #[serde(default)]
    project_id: String,
    content: String,
    #[serde(default)]
    description: String,
}

// dex:group group-id:todoist group-label:"Todoist"
// dex:explanation text:"Complete the Flow with the selected Todoist result."
struct CompleteCreateTask;

impl Step for CompleteCreateTask {
    type Input = MutationResult<Option<Task>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:todoist group-label:"Todoist"
// dex:explanation text:"Create a Todoist task from the supplied fields."
struct PrepareCreateTask {
    creation: Arc<MutationStep<CreateTaskInput, CreateTaskOperation>>,
}
impl Step for PrepareCreateTask {
    type Input = CreateTaskRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let creation_input = CreateTaskInput {
            project_id: input.project_id,
            content: input.content,
            description: input.description,
        };
        Ok(StepDecision::go_to::<
            MutationStep<CreateTaskInput, CreateTaskOperation>,
        >(&self.creation, creation_input))
    }
}

struct CreateTaskFlow {
    start: PrepareCreateTask,
    creation: Arc<MutationStep<CreateTaskInput, CreateTaskOperation>>,
    complete: CompleteCreateTask,
}

impl CreateTaskFlow {
    fn new(operation: CreateTaskOperation) -> Result<Self, ValidationError> {
        let complete = CompleteCreateTask;
        let config = MutationStepConfig::new(
            "CreateTask",
            StepAnnotations::new(
                "todoist",
                "CreateTask",
                "Create a Todoist task from the supplied fields.",
            ),
            operation,
            ConnectionRef::new("todoist", CONNECTION_NAME),
            |input: &CreateTaskInput| input.clone(),
            BTreeMap::from([("created".to_owned(), BranchTarget::to(&complete))]),
        );
        let creation = Arc::new(new_create_task_step(config)?);
        Ok(Self {
            start: PrepareCreateTask {
                creation: creation.clone(),
            },
            creation,
            complete,
        })
    }
}

impl Flow for CreateTaskFlow {
    type StartInput = CreateTaskRequest;

    fn flow_type(&self) -> &'static str {
        "RustTodoistCreateTask"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<MutationStep<CreateTaskInput, CreateTaskOperation>>(&self.creation)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreateTaskFlow::new(client.create_task())?)
}

#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = Arc::new(support::fixture::RecordedProvider::new(
        "createTask-readback-503-then-read-again",
    ));
    let client = fixture.client()?;
    let result: Task = support::read_once(
        || CreateTaskFlow::new(client.create_task()),
        serde_json::from_value(fixture.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        fixture.scenario["expected"]["output"]
    );
    assert_eq!(fixture.calls.load(std::sync::atomic::Ordering::SeqCst), 3);
    Ok(())
}
