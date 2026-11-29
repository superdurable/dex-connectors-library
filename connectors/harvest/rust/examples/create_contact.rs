// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_harvest::{
    Client, ContactRecord, CreateContactInput, HarvestCreation, new_create_contact_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "harvest";

// dex:group group-id:harvest-create group-label:"Harvest create"
// dex:explanation text:"Return the created Harvest record."
struct ReturnCreatedRecord;

impl Step for ReturnCreatedRecord {
    type Input = MutationResult<Option<ContactRecord>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CreateContactFlow {
    create: MutationStep<CreateContactInput, HarvestCreation<CreateContactInput, ContactRecord>>,
    complete: ReturnCreatedRecord,
}

impl CreateContactFlow {
    fn new(
        operation: HarvestCreation<CreateContactInput, ContactRecord>,
    ) -> Result<Self, ValidationError> {
        let complete = ReturnCreatedRecord;
        let config = MutationStepConfig::new(
            "CreateContact",
            StepAnnotations::new(
                "harvest-create",
                "Harvest create",
                "Create a Harvest contact.",
            ),
            operation,
            ConnectionRef::new("harvest", CONNECTION_NAME),
            |input: &CreateContactInput| input.clone(),
            BTreeMap::from([("created".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            create: new_create_contact_step(config)?,
            complete,
        })
    }
}

impl Flow for CreateContactFlow {
    type StartInput = CreateContactInput;

    fn flow_type(&self) -> &'static str {
        "RustHarvestCreateContact"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.create).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreateContactFlow::new(client.create_contact())?)
}

#[test]
fn retries_and_returns_the_recorded_result() -> Result<(), Box<dyn Error>> {
    support::fixture::verify::<_, ContactRecord>("createContact", |client| {
        CreateContactFlow::new(client.create_contact())
    })
}
