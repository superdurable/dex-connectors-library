// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_dedao::{
    Client, GetNoteTaskStatusInput, GetNoteTaskStatusOperation, GetNoteTaskStatusOutput,
    new_get_note_task_status_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "dedao";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct NoteTaskStatusRequest {
    #[serde(rename = "taskID")]
    task_id: String,
}

// dex:group group-id:get-note-task-status group-label:"GetNoteTaskStatus"
// dex:explanation text:"Complete the Flow with the selected Dedao result."
struct CompleteGetNoteTaskStatus;

impl Step for CompleteGetNoteTaskStatus {
    type Input = QueryResult<Option<GetNoteTaskStatusOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:dedao group-label:"Dedao"
// dex:explanation text:"Map the caller's selection to the Dedao query."
struct PrepareGetNoteTaskStatus {
    query: Arc<QueryStep<GetNoteTaskStatusInput, GetNoteTaskStatusOperation>>,
}
impl Step for PrepareGetNoteTaskStatus {
    type Input = NoteTaskStatusRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = GetNoteTaskStatusInput {
            task_id: request.task_id,
        };
        Ok(StepDecision::go_to::<
            QueryStep<GetNoteTaskStatusInput, GetNoteTaskStatusOperation>,
        >(&self.query, filters))
    }
}

struct GetNoteTaskStatusFlow {
    start: PrepareGetNoteTaskStatus,
    query: Arc<QueryStep<GetNoteTaskStatusInput, GetNoteTaskStatusOperation>>,
    complete: CompleteGetNoteTaskStatus,
}

impl GetNoteTaskStatusFlow {
    fn new(operation: GetNoteTaskStatusOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetNoteTaskStatus;
        let config = QueryStepConfig::new(
            "GetNoteTaskStatus",
            StepAnnotations::new(
                "get-note-task-status",
                "GetNoteTaskStatus",
                "Read the status of an existing note-save task.",
            ),
            operation,
            ConnectionRef::new("dedao", CONNECTION_NAME),
            |input: &GetNoteTaskStatusInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_note_task_status_step(config)?);
        Ok(Self {
            start: PrepareGetNoteTaskStatus {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetNoteTaskStatusFlow {
    type StartInput = NoteTaskStatusRequest;

    fn flow_type(&self) -> &'static str {
        "RustDedaoGetNoteTaskStatus"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetNoteTaskStatusInput, GetNoteTaskStatusOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetNoteTaskStatusFlow::new(client.get_note_task_status())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getNoteTaskStatus")?;
    let client = fixture.client()?;
    let result: GetNoteTaskStatusOutput = support::read_once(
        || GetNoteTaskStatusFlow::new(client.get_note_task_status()),
        NoteTaskStatusRequest {
            task_id: "69c3995e99f5a67e".into(),
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
