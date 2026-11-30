// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_close::{
    Client, Task, UpdateTaskInput, UpdateTaskOperation, new_update_task_step,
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

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Return the updated Close record."
struct ReturnUpdatedRecord;

impl Step for ReturnUpdatedRecord {
    type Input = MutationResult<Option<Task>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdateTaskFlow {
    replacement: MutationStep<UpdateTaskInput, UpdateTaskOperation>,
    complete: ReturnUpdatedRecord,
}

impl UpdateTaskFlow {
    fn new(operation: UpdateTaskOperation) -> Result<Self, ValidationError> {
        let complete = ReturnUpdatedRecord;
        let config = MutationStepConfig::new(
            "UpdateTask",
            StepAnnotations::new("close", "Close", "Replace the selected Close task fields."),
            operation,
            ConnectionRef::new("close", CONNECTION_NAME),
            |input: &UpdateTaskInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            replacement: new_update_task_step(config)?,
            complete,
        })
    }
}

impl Flow for UpdateTaskFlow {
    type StartInput = UpdateTaskInput;

    fn flow_type(&self) -> &'static str {
        "RustCloseUpdateTask"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.replacement).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdateTaskFlow::new(client.update_task())?)
}

#[test]
fn retries_and_returns_update_task() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("updateTask")?;
    let client = provider.client()?;
    let result: Task = support::read_once(
        || UpdateTaskFlow::new(client.update_task()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
