// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_close::{Client, GetNoteInput, GetNoteOperation, Note, new_get_note_step};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "close";

/// Start input for the Close query.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct GetNoteRequest {
    note_id: String,
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Complete the Flow with the selected Close result."
struct CompleteGetNote;

impl Step for CompleteGetNote {
    type Input = QueryResult<Option<Note>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Read the selected note from Close."
struct PrepareGetNote {
    query: Arc<QueryStep<GetNoteInput, GetNoteOperation>>,
}
impl Step for PrepareGetNote {
    type Input = GetNoteRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let query_input = GetNoteInput {
            note_id: input.note_id,
        };
        Ok(StepDecision::go_to::<
            QueryStep<GetNoteInput, GetNoteOperation>,
        >(&self.query, query_input))
    }
}

struct GetNoteFlow {
    start: PrepareGetNote,
    query: Arc<QueryStep<GetNoteInput, GetNoteOperation>>,
    complete: CompleteGetNote,
}

impl GetNoteFlow {
    fn new(operation: GetNoteOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetNote;
        let config = QueryStepConfig::new(
            "GetNote",
            StepAnnotations::new("close", "GetNote", "Read the selected note from Close."),
            operation,
            ConnectionRef::new("close", CONNECTION_NAME),
            |input: &GetNoteInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_note_step(config)?);
        Ok(Self {
            start: PrepareGetNote {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetNoteFlow {
    type StartInput = GetNoteRequest;

    fn flow_type(&self) -> &'static str {
        "RustCloseGetNote"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetNoteInput, GetNoteOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetNoteFlow::new(client.get_note())?)
}

#[test]
fn retries_and_returns_get_note() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("getNote")?;
    let client = provider.client()?;
    let result: Note = support::read_once(
        || GetNoteFlow::new(client.get_note()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
