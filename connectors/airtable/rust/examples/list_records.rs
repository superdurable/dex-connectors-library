// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_airtable::{
    Client, ListRecordsInput, ListRecordsOperation, RecordPage, new_list_records_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "airtable";

// dex:group group-id:list-records group-label:"ListRecords"
// dex:explanation text:"Complete the Flow with the selected Airtable result."
struct CompleteListRecords;

impl Step for CompleteListRecords {
    type Input = QueryResult<Option<RecordPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:airtable group-label:"Airtable"
// dex:explanation text:"Map the caller's selection to the Airtable query."
struct PrepareListRecords {
    query: Arc<QueryStep<ListRecordsInput, ListRecordsOperation>>,
}
impl Step for PrepareListRecords {
    type Input = ListRecordsInput;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<ListRecordsInput, ListRecordsOperation>,
        >(&self.query, input))
    }
}

struct ListRecordsFlow {
    start: PrepareListRecords,
    query: Arc<QueryStep<ListRecordsInput, ListRecordsOperation>>,
    complete: CompleteListRecords,
}

impl ListRecordsFlow {
    fn new(operation: ListRecordsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListRecords;
        let config = QueryStepConfig::new(
            "ListRecords",
            StepAnnotations::new(
                "list-records",
                "ListRecords",
                "Read one page of Airtable records.",
            ),
            operation,
            ConnectionRef::new("airtable", CONNECTION_NAME),
            |input: &ListRecordsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_records_step(config)?);
        Ok(Self {
            start: PrepareListRecords {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListRecordsFlow {
    type StartInput = ListRecordsInput;

    fn flow_type(&self) -> &'static str {
        "RustAirtableListRecords"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListRecordsInput, ListRecordsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListRecordsFlow::new(client.list_records())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = Arc::new(support::fixture::RecordedProvider::new(
        "listRecords-success",
    ));
    let client = fixture.client()?;
    let result: RecordPage = support::read_once(
        || ListRecordsFlow::new(client.list_records()),
        serde_json::from_value(fixture.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        fixture.scenario["expected"]["output"]
    );
    assert_eq!(fixture.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
