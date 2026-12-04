// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_close::{
    Client, ListNotesInput, ListNotesOperation, NotePage, new_list_notes_step,
};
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
struct ListNotesRequest {
    lead_id: String,
    #[serde(default)]
    skip: i64,
    #[serde(default)]
    limit: i64,
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Complete the Flow with the selected Close result."
struct CompleteListNotes;

impl Step for CompleteListNotes {
    type Input = QueryResult<Option<NotePage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Read a page of notes from Close."
struct PrepareListNotes {
    query: Arc<QueryStep<ListNotesInput, ListNotesOperation>>,
}
impl Step for PrepareListNotes {
    type Input = ListNotesRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let query_input = ListNotesInput {
            lead_id: input.lead_id,
            skip: input.skip,
            limit: input.limit,
        };
        Ok(StepDecision::go_to::<
            QueryStep<ListNotesInput, ListNotesOperation>,
        >(&self.query, query_input))
    }
}

struct ListNotesFlow {
    start: PrepareListNotes,
    query: Arc<QueryStep<ListNotesInput, ListNotesOperation>>,
    complete: CompleteListNotes,
}

impl ListNotesFlow {
    fn new(operation: ListNotesOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListNotes;
        let config = QueryStepConfig::new(
            "ListNotes",
            StepAnnotations::new("close", "ListNotes", "Read a page of notes from Close."),
            operation,
            ConnectionRef::new("close", CONNECTION_NAME),
            |input: &ListNotesInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_notes_step(config)?);
        Ok(Self {
            start: PrepareListNotes {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListNotesFlow {
    type StartInput = ListNotesRequest;

    fn flow_type(&self) -> &'static str {
        "RustCloseListNotes"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListNotesInput, ListNotesOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListNotesFlow::new(client.list_notes())?)
}

#[test]
fn retries_and_returns_list_notes() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("listNotes")?;
    let client = provider.client()?;
    let result: NotePage = support::read_once(
        || ListNotesFlow::new(client.list_notes()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
