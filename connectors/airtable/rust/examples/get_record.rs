// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_airtable::{
    Client, GetRecordInput, GetRecordOperation, Record, new_get_record_step,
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

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct GetRecordRequest {
    base_id: String,
    table_id_or_name: String,
    record_id: String,
}

// dex:group group-id:get-record group-label:"GetRecord"
// dex:explanation text:"Complete the Flow with the selected Airtable result."
struct CompleteGetRecord;

impl Step for CompleteGetRecord {
    type Input = QueryResult<Option<Record>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:airtable group-label:"Airtable"
// dex:explanation text:"Map the caller's selection to the Airtable query."
struct PrepareGetRecord {
    query: Arc<QueryStep<GetRecordInput, GetRecordOperation>>,
}
impl Step for PrepareGetRecord {
    type Input = GetRecordRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let filters = GetRecordInput {
            base_id: input.base_id,
            table_id_or_name: input.table_id_or_name,
            record_id: input.record_id,
        };
        Ok(StepDecision::go_to::<
            QueryStep<GetRecordInput, GetRecordOperation>,
        >(&self.query, filters))
    }
}

struct GetRecordFlow {
    start: PrepareGetRecord,
    query: Arc<QueryStep<GetRecordInput, GetRecordOperation>>,
    complete: CompleteGetRecord,
}

impl GetRecordFlow {
    fn new(operation: GetRecordOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetRecord;
        let config = QueryStepConfig::new(
            "GetRecord",
            StepAnnotations::new(
                "get-record",
                "GetRecord",
                "Read the selected Airtable record.",
            ),
            operation,
            ConnectionRef::new("airtable", CONNECTION_NAME),
            |input: &GetRecordInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_record_step(config)?);
        Ok(Self {
            start: PrepareGetRecord {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetRecordFlow {
    type StartInput = GetRecordRequest;

    fn flow_type(&self) -> &'static str {
        "RustAirtableGetRecord"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetRecordInput, GetRecordOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetRecordFlow::new(client.get_record())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = Arc::new(support::fixture::RecordedProvider::new("getRecord-success"));
    let client = fixture.client()?;
    let result: Record = support::read_once(
        || GetRecordFlow::new(client.get_record()),
        serde_json::from_value(fixture.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        fixture.scenario["expected"]["output"]
    );
    assert_eq!(fixture.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
