// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_airtable::{
    Client, UpdateRecordsInput, UpdateRecordsOperation, UpdatedRecords, new_update_records_step,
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

// dex:group group-id:update-records group-label:"UpdateRecords"
// dex:explanation text:"Complete the Flow with the selected Airtable result."
struct CompleteUpdateRecords;

impl Step for CompleteUpdateRecords {
    type Input = MutationResult<Option<UpdatedRecords>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:airtable group-label:"Airtable"
// dex:explanation text:"Map the caller's selection to the Airtable update."
struct PrepareUpdateRecords {
    update: Arc<MutationStep<UpdateRecordsInput, UpdateRecordsOperation>>,
}
impl Step for PrepareUpdateRecords {
    type Input = UpdateRecordsInput;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            MutationStep<UpdateRecordsInput, UpdateRecordsOperation>,
        >(&self.update, input))
    }
}

struct UpdateRecordsFlow {
    start: PrepareUpdateRecords,
    update: Arc<MutationStep<UpdateRecordsInput, UpdateRecordsOperation>>,
    complete: CompleteUpdateRecords,
}

impl UpdateRecordsFlow {
    fn new(operation: UpdateRecordsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteUpdateRecords;
        let config = MutationStepConfig::new(
            "UpdateRecords",
            StepAnnotations::new(
                "update-records",
                "UpdateRecords",
                "Update named fields in the selected table.",
            ),
            operation,
            ConnectionRef::new("airtable", CONNECTION_NAME),
            |input: &UpdateRecordsInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        let update = Arc::new(new_update_records_step(config)?);
        Ok(Self {
            start: PrepareUpdateRecords {
                update: update.clone(),
            },
            update,
            complete,
        })
    }
}

impl Flow for UpdateRecordsFlow {
    type StartInput = UpdateRecordsInput;

    fn flow_type(&self) -> &'static str {
        "RustAirtableUpdateRecords"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<MutationStep<UpdateRecordsInput, UpdateRecordsOperation>>(&self.update)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdateRecordsFlow::new(client.update_records())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = Arc::new(support::fixture::RecordedProvider::new(
        "updateRecords-transport-after-send-converges",
    ));
    let client = fixture.client()?;
    let result: UpdatedRecords = support::read_once(
        || UpdateRecordsFlow::new(client.update_records()),
        serde_json::from_value(fixture.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        fixture.scenario["expected"]["output"]
    );
    assert_eq!(fixture.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
