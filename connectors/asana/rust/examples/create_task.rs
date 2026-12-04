// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_asana::{
    Client, CreateTaskInput, CreateTaskOperation, CreateTaskOutput, new_create_task_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "asana";

// dex:group group-id:asana group-label:"Asana"
// dex:explanation text:"Return the createTask result."
struct ReturnCreatedTask;

impl Step for ReturnCreatedTask {
    type Input = MutationResult<Option<CreateTaskOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CreateTaskFlow {
    write: MutationStep<CreateTaskInput, CreateTaskOperation>,
    complete: ReturnCreatedTask,
}

impl CreateTaskFlow {
    fn new(operation: CreateTaskOperation) -> Result<Self, ValidationError> {
        let complete = ReturnCreatedTask;
        let config = MutationStepConfig::new(
            "CreateTask",
            StepAnnotations::new(
                "asana",
                "Asana",
                "Create the task and return its confirmed identity.",
            ),
            operation,
            ConnectionRef::new("asana", CONNECTION_NAME),
            |input: &CreateTaskInput| input.clone(),
            BTreeMap::from([("created".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            write: new_create_task_step(config)?,
            complete,
        })
    }
}

impl Flow for CreateTaskFlow {
    type StartInput = CreateTaskInput;

    fn flow_type(&self) -> &'static str {
        "RustAsanaCreateTask"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.write).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreateTaskFlow::new(client.create_task())?)
}
#[test]
fn recovers_accepted_id_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("createTask")?;
    let client = fixture.client()?;
    let result: CreateTaskOutput = support::run_flow(
        || CreateTaskFlow::new(client.create_task()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
