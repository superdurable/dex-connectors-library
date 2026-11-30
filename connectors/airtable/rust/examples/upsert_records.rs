// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_airtable::{
    Client, UpsertRecordsInput, UpsertRecordsOperation, UpsertedRecords, new_upsert_records_step,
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

// dex:group group-id:upsert-records group-label:"UpsertRecords"
// dex:explanation text:"Complete the Flow with the selected Airtable result."
struct CompleteUpsertRecords;

impl Step for CompleteUpsertRecords {
    type Input = MutationResult<Option<UpsertedRecords>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:airtable group-label:"Airtable"
// dex:explanation text:"Map the caller's selection to the Airtable upsert."
struct PrepareUpsertRecords {
    upsert: Arc<MutationStep<UpsertRecordsInput, UpsertRecordsOperation>>,
}
impl Step for PrepareUpsertRecords {
    type Input = UpsertRecordsInput;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            MutationStep<UpsertRecordsInput, UpsertRecordsOperation>,
        >(&self.upsert, input))
    }
}

struct UpsertRecordsFlow {
    start: PrepareUpsertRecords,
    upsert: Arc<MutationStep<UpsertRecordsInput, UpsertRecordsOperation>>,
    complete: CompleteUpsertRecords,
}

impl UpsertRecordsFlow {
    fn new(operation: UpsertRecordsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteUpsertRecords;
        let config = MutationStepConfig::new(
            "UpsertRecords",
            StepAnnotations::new(
                "upsert-records",
                "UpsertRecords",
                "Merge records by the supplied field values.",
            ),
            operation,
            ConnectionRef::new("airtable", CONNECTION_NAME),
            |input: &UpsertRecordsInput| input.clone(),
            BTreeMap::from([("upserted".to_owned(), BranchTarget::to(&complete))]),
        );
        let upsert = Arc::new(new_upsert_records_step(config)?);
        Ok(Self {
            start: PrepareUpsertRecords {
                upsert: upsert.clone(),
            },
            upsert,
            complete,
        })
    }
}

impl Flow for UpsertRecordsFlow {
    type StartInput = UpsertRecordsInput;

    fn flow_type(&self) -> &'static str {
        "RustAirtableUpsertRecords"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<MutationStep<UpsertRecordsInput, UpsertRecordsOperation>>(&self.upsert)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpsertRecordsFlow::new(client.upsert_records())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = Arc::new(support::fixture::RecordedProvider::new(
        "upsertRecords-transport-after-send-converges",
    ));
    let client = fixture.client()?;
    let result: UpsertedRecords = support::read_once(
        || UpsertRecordsFlow::new(client.upsert_records()),
        serde_json::from_value(fixture.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        fixture.scenario["expected"]["output"]
    );
    assert_eq!(fixture.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
