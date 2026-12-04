// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_close::{
    Client, Note, UpdateNoteInput, UpdateNoteOperation, new_update_note_step,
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
    type Input = MutationResult<Option<Note>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdateNoteFlow {
    replacement: MutationStep<UpdateNoteInput, UpdateNoteOperation>,
    complete: ReturnUpdatedRecord,
}

impl UpdateNoteFlow {
    fn new(operation: UpdateNoteOperation) -> Result<Self, ValidationError> {
        let complete = ReturnUpdatedRecord;
        let config = MutationStepConfig::new(
            "UpdateNote",
            StepAnnotations::new("close", "Close", "Replace the selected Close note fields."),
            operation,
            ConnectionRef::new("close", CONNECTION_NAME),
            |input: &UpdateNoteInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            replacement: new_update_note_step(config)?,
            complete,
        })
    }
}

impl Flow for UpdateNoteFlow {
    type StartInput = UpdateNoteInput;

    fn flow_type(&self) -> &'static str {
        "RustCloseUpdateNote"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.replacement).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdateNoteFlow::new(client.update_note())?)
}

#[test]
fn retries_and_returns_update_note() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("updateNote")?;
    let client = provider.client()?;
    let result: Note = support::read_once(
        || UpdateNoteFlow::new(client.update_note()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
