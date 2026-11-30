// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_close::{
    Client, CreateNoteInput, CreateNoteOperation, Note, new_create_note_step,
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
// dex:explanation text:"Return the confirmed Close record."
struct ReturnRecord;

impl Step for ReturnRecord {
    type Input = MutationResult<Option<Note>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CreateNoteFlow {
    write: MutationStep<CreateNoteInput, CreateNoteOperation>,
    complete: ReturnRecord,
}

impl CreateNoteFlow {
    fn new(operation: CreateNoteOperation) -> Result<Self, ValidationError> {
        let complete = ReturnRecord;
        let config = MutationStepConfig::new(
            "CreateNote",
            StepAnnotations::new("close", "Close", "Create a Close note."),
            operation,
            ConnectionRef::new("close", CONNECTION_NAME),
            |input: &CreateNoteInput| input.clone(),
            BTreeMap::from([("created".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            write: new_create_note_step(config)?,
            complete,
        })
    }
}

impl Flow for CreateNoteFlow {
    type StartInput = CreateNoteInput;

    fn flow_type(&self) -> &'static str {
        "RustCloseCreateNote"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.write).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreateNoteFlow::new(client.create_note())?)
}

#[test]
fn retries_and_returns_create_note() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("createNote")?;
    let client = provider.client()?;
    let result: Note = support::read_once(
        || CreateNoteFlow::new(client.create_note()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
