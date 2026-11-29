// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_asana::{
    Client, UpdateTaskInput, UpdateTaskOperation, UpdateTaskOutput, new_update_task_step,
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
// dex:explanation text:"Return the updateTask result."
struct ReturnUpdatedTask;

impl Step for ReturnUpdatedTask {
    type Input = MutationResult<Option<UpdateTaskOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdateTaskFlow {
    update: MutationStep<UpdateTaskInput, UpdateTaskOperation>,
    complete: ReturnUpdatedTask,
}

impl UpdateTaskFlow {
    fn new(operation: UpdateTaskOperation) -> Result<Self, ValidationError> {
        let complete = ReturnUpdatedTask;
        let config = MutationStepConfig::new(
            "UpdateTask",
            StepAnnotations::new(
                "asana",
                "Asana",
                "Move the task to the section, then set its fields.",
            ),
            operation,
            ConnectionRef::new("asana", CONNECTION_NAME),
            |input: &UpdateTaskInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            update: new_update_task_step(config)?,
            complete,
        })
    }
}

impl Flow for UpdateTaskFlow {
    type StartInput = UpdateTaskInput;

    fn flow_type(&self) -> &'static str {
        "RustAsanaUpdateTask"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.update).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdateTaskFlow::new(client.update_task())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("updateTask")?;
    let client = fixture.client()?;
    let result: UpdateTaskOutput = support::run_flow(
        || UpdateTaskFlow::new(client.update_task()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
