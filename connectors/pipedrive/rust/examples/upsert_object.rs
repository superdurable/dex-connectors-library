// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_pipedrive::{
    Client, UpsertObjectInput, UpsertObjectOperation, UpsertedObject, new_upsert_object_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::{collections::BTreeMap, error::Error, sync::Arc};

const CONNECTION_NAME: &str = "pipedrive";

// dex:group group-id:pipedrive-records group-label:"Pipedrive records"
// dex:explanation text:"Return the record data provided by the Pipedrive upsert."
struct ReturnRecords;

impl Step for ReturnRecords {
    type Input = MutationResult<Option<UpsertedObject>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpsertObjectFlow {
    upsert: MutationStep<UpsertObjectInput, UpsertObjectOperation>,
    complete: ReturnRecords,
}

impl UpsertObjectFlow {
    fn new(operation: UpsertObjectOperation) -> Result<Self, ValidationError> {
        let complete = ReturnRecords;
        let config = MutationStepConfig::new(
            "UpsertObject",
            StepAnnotations::new(
                "pipedrive-records",
                "Pipedrive records",
                "Resolve the identity and create or update the exact Pipedrive record.",
            ),
            operation,
            ConnectionRef::new("pipedrive", CONNECTION_NAME),
            |input: &UpsertObjectInput| input.clone(),
            BTreeMap::from([("upserted".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            upsert: new_upsert_object_step(config)?,
            complete,
        })
    }
}

impl Flow for UpsertObjectFlow {
    type StartInput = UpsertObjectInput;

    fn flow_type(&self) -> &'static str {
        "RustPipedriveUpsertObject"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.upsert).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpsertObjectFlow::new(client.upsert_object())?)
}

#[test]
fn retries_and_reads_back_accepted_create_in_dex() -> Result<(), Box<dyn Error>> {
    use serde_json::json;
    use support::fixture::RecordedProvider;

    let routine = RecordedProvider::new("upsertObject-create-success")?;
    let client = routine.client()?;
    let result: UpsertedObject = support::read_once(
        || UpsertObjectFlow::new(client.upsert_object()),
        routine.input(),
    )?;
    routine.verify(result);

    let accepted = RecordedProvider::scenario("upsertObject-accepted-readback-get-503")?;
    let updated = RecordedProvider::scenario("upsertObject-update-success")?;
    let mut exchanges = accepted["exchanges"].as_array().unwrap().clone();
    let patch = updated["exchanges"][1].clone();
    let mut read_back = exchanges[3].clone();
    read_back["status"] = json!(200);
    read_back["body"] = patch["body"].clone();
    exchanges.extend([read_back, patch]);
    let fixture = RecordedProvider::from_exchanges(updated, exchanges)?;
    let client = fixture.client()?;
    let result: UpsertedObject = support::read_once(
        || UpsertObjectFlow::new(client.upsert_object()),
        fixture.input(),
    )?;
    fixture.verify(result);
    Ok(())
}
