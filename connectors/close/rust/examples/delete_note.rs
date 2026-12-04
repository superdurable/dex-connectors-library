// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_close::{
    Client, DeleteNoteInput, DeleteNoteOperation, DeletedNote, new_delete_note_step,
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

/// Start input for the Close deletion.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct DeleteNoteRequest {
    note_id: String,
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Complete the Flow with the selected Close result."
struct CompleteDeleteNote;

impl Step for CompleteDeleteNote {
    type Input = MutationResult<Option<DeletedNote>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Delete the selected Close note."
struct PrepareDeleteNote {
    deletion: Arc<MutationStep<DeleteNoteInput, DeleteNoteOperation>>,
}
impl Step for PrepareDeleteNote {
    type Input = DeleteNoteRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let deletion_input = DeleteNoteInput {
            note_id: input.note_id,
        };
        Ok(StepDecision::go_to::<
            MutationStep<DeleteNoteInput, DeleteNoteOperation>,
        >(&self.deletion, deletion_input))
    }
}

struct DeleteNoteFlow {
    start: PrepareDeleteNote,
    deletion: Arc<MutationStep<DeleteNoteInput, DeleteNoteOperation>>,
    complete: CompleteDeleteNote,
}

impl DeleteNoteFlow {
    fn new(operation: DeleteNoteOperation) -> Result<Self, ValidationError> {
        let complete = CompleteDeleteNote;
        let config = MutationStepConfig::new(
            "DeleteNote",
            StepAnnotations::new("close", "DeleteNote", "Delete the selected Close note."),
            operation,
            ConnectionRef::new("close", CONNECTION_NAME),
            |input: &DeleteNoteInput| input.clone(),
            BTreeMap::from([("deleted".to_owned(), BranchTarget::to(&complete))]),
        );
        let deletion = Arc::new(new_delete_note_step(config)?);
        Ok(Self {
            start: PrepareDeleteNote {
                deletion: deletion.clone(),
            },
            deletion,
            complete,
        })
    }
}

impl Flow for DeleteNoteFlow {
    type StartInput = DeleteNoteRequest;

    fn flow_type(&self) -> &'static str {
        "RustCloseDeleteNote"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<MutationStep<DeleteNoteInput, DeleteNoteOperation>>(&self.deletion)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DeleteNoteFlow::new(client.delete_note())?)
}

#[test]
fn retries_and_returns_delete_note() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("deleteNote")?;
    let client = provider.client()?;
    let result: DeletedNote = support::read_once(
        || DeleteNoteFlow::new(client.delete_note()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
