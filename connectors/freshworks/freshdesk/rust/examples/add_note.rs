// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_freshworks_freshdesk::{
    AddNoteInput, AddNoteOperation, AddNoteOutput, Client, new_add_note_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::{collections::BTreeMap, error::Error, sync::Arc};

const CONNECTION_NAME: &str = "freshdesk";

// dex:group group-id:freshdesk-records group-label:"Freshdesk records"
// dex:explanation text:"Return the ticket data provided by the Freshdesk query."
struct ReturnTickets;

impl Step for ReturnTickets {
    type Input = MutationResult<Option<AddNoteOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct AddNoteFlow {
    write: MutationStep<AddNoteInput, AddNoteOperation>,
    complete: ReturnTickets,
}

impl AddNoteFlow {
    fn new(operation: AddNoteOperation) -> Result<Self, ValidationError> {
        let complete = ReturnTickets;
        let config = MutationStepConfig::new(
            "AddNote",
            StepAnnotations::new(
                "freshdesk-records",
                "Freshdesk records",
                "Add a private note or a public reply to the selected ticket.",
            ),
            operation,
            ConnectionRef::new("freshdesk", CONNECTION_NAME),
            |input: &AddNoteInput| input.clone(),
            BTreeMap::from([("added".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            write: new_add_note_step(config)?,
            complete,
        })
    }
}

impl Flow for AddNoteFlow {
    type StartInput = AddNoteInput;

    fn flow_type(&self) -> &'static str {
        "RustFreshdeskAddNote"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.write).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(AddNoteFlow::new(client.add_note())?)
}

#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProvider::new("addNote-added")?;
    let client = fixture.client()?;
    let result: AddNoteOutput =
        support::read_once(|| AddNoteFlow::new(client.add_note()), fixture.input())?;
    fixture.verify(result);
    Ok(())
}
