// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_airtable::{
    Client, DeleteRecordInput, DeleteRecordOperation, DeletedRecord, new_delete_record_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "airtable";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct DeleteRecordRequest {
    base_id: String,
    table_id_or_name: String,
    record_id: String,
}

// dex:group group-id:delete-record group-label:"DeleteRecord"
// dex:explanation text:"Complete the Flow with the selected Airtable result."
struct CompleteDeleteRecord;

impl Step for CompleteDeleteRecord {
    type Input = MutationResult<Option<DeletedRecord>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:airtable group-label:"Airtable"
// dex:explanation text:"Map the caller's selection to the Airtable deletion."
struct PrepareDeleteRecord {
    deletion: Arc<MutationStep<DeleteRecordInput, DeleteRecordOperation>>,
}
impl Step for PrepareDeleteRecord {
    type Input = DeleteRecordRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let selection = DeleteRecordInput {
            base_id: input.base_id,
            table_id_or_name: input.table_id_or_name,
            record_id: input.record_id,
        };
        Ok(StepDecision::go_to::<
            MutationStep<DeleteRecordInput, DeleteRecordOperation>,
        >(&self.deletion, selection))
    }
}

struct DeleteRecordFlow {
    start: PrepareDeleteRecord,
    deletion: Arc<MutationStep<DeleteRecordInput, DeleteRecordOperation>>,
    complete: CompleteDeleteRecord,
}

impl DeleteRecordFlow {
    fn new(operation: DeleteRecordOperation) -> Result<Self, ValidationError> {
        let complete = CompleteDeleteRecord;
        let config = MutationStepConfig::new(
            "DeleteRecord",
            StepAnnotations::new(
                "delete-record",
                "DeleteRecord",
                "Delete the selected Airtable record.",
            ),
            operation,
            ConnectionRef::new("airtable", CONNECTION_NAME),
            |input: &DeleteRecordInput| input.clone(),
            BTreeMap::from([("deleted".to_owned(), BranchTarget::to(&complete))]),
        );
        let deletion = Arc::new(new_delete_record_step(config)?);
        Ok(Self {
            start: PrepareDeleteRecord {
                deletion: deletion.clone(),
            },
            deletion,
            complete,
        })
    }
}

impl Flow for DeleteRecordFlow {
    type StartInput = DeleteRecordRequest;

    fn flow_type(&self) -> &'static str {
        "RustAirtableDeleteRecord"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<MutationStep<DeleteRecordInput, DeleteRecordOperation>>(&self.deletion)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DeleteRecordFlow::new(client.delete_record())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = Arc::new(support::fixture::RecordedProvider::new(
        "deleteRecord-retries-absence-after-dispatch",
    ));
    let client = fixture.client()?;
    let result: DeletedRecord = support::read_once(
        || DeleteRecordFlow::new(client.delete_record()),
        serde_json::from_value(fixture.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        fixture.scenario["expected"]["output"]
    );
    assert_eq!(fixture.calls.load(std::sync::atomic::Ordering::SeqCst), 3);
    Ok(())
}
