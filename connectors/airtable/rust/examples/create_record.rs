// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_airtable::{
    Client, CreateRecordInput, CreateRecordOperation, Record, new_create_record_step,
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

// dex:group group-id:create-record group-label:"CreateRecord"
// dex:explanation text:"Complete the Flow with the selected Airtable result."
struct CompleteCreateRecord;

impl Step for CompleteCreateRecord {
    type Input = MutationResult<Option<Record>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:airtable group-label:"Airtable"
// dex:explanation text:"Map the caller's selection to the Airtable create."
struct PrepareCreateRecord {
    create: Arc<MutationStep<CreateRecordInput, CreateRecordOperation>>,
}
impl Step for PrepareCreateRecord {
    type Input = CreateRecordInput;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            MutationStep<CreateRecordInput, CreateRecordOperation>,
        >(&self.create, input))
    }
}

struct CreateRecordFlow {
    start: PrepareCreateRecord,
    create: Arc<MutationStep<CreateRecordInput, CreateRecordOperation>>,
    complete: CompleteCreateRecord,
}

impl CreateRecordFlow {
    fn new(operation: CreateRecordOperation) -> Result<Self, ValidationError> {
        let complete = CompleteCreateRecord;
        let config = MutationStepConfig::new(
            "CreateRecord",
            StepAnnotations::new(
                "create-record",
                "CreateRecord",
                "Create one record in the selected Airtable table.",
            ),
            operation,
            ConnectionRef::new("airtable", CONNECTION_NAME),
            |input: &CreateRecordInput| input.clone(),
            BTreeMap::from([("created".to_owned(), BranchTarget::to(&complete))]),
        );
        let create = Arc::new(new_create_record_step(config)?);
        Ok(Self {
            start: PrepareCreateRecord {
                create: create.clone(),
            },
            create,
            complete,
        })
    }
}

impl Flow for CreateRecordFlow {
    type StartInput = CreateRecordInput;

    fn flow_type(&self) -> &'static str {
        "RustAirtableCreateRecord"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<MutationStep<CreateRecordInput, CreateRecordOperation>>(&self.create)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreateRecordFlow::new(client.create_record())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    verify_create_retry("createRecord-retries-deferred-write")?;
    verify_create_retry("createRecord-lost-response-then-created")
}
#[cfg(test)]
fn verify_create_retry(scenario: &str) -> Result<(), Box<dyn Error>> {
    let fixture = Arc::new(support::fixture::RecordedProvider::new(scenario));
    let client = fixture.client()?;
    let result: Record = support::read_once(
        || CreateRecordFlow::new(client.create_record()),
        serde_json::from_value(fixture.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        fixture.scenario["expected"]["output"]
    );
    assert_eq!(fixture.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
