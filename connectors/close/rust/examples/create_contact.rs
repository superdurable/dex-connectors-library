// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_close::{
    Client, Contact, CreateContactInput, CreateContactOperation, new_create_contact_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "close";

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Return the confirmed Close record."
struct ReturnRecord;

impl Step for ReturnRecord {
    type Input = MutationResult<Option<Contact>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CreateContactFlow {
    write: MutationStep<CreateContactInput, CreateContactOperation>,
    complete: ReturnRecord,
}

impl CreateContactFlow {
    fn new(operation: CreateContactOperation) -> Result<Self, ValidationError> {
        let complete = ReturnRecord;
        let config = MutationStepConfig::new(
            "CreateContact",
            StepAnnotations::new("close", "Close", "Create a Close contact."),
            operation,
            ConnectionRef::new("close", CONNECTION_NAME),
            |input: &CreateContactInput| input.clone(),
            BTreeMap::from([("created".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            write: new_create_contact_step(config)?,
            complete,
        })
    }
}

impl Flow for CreateContactFlow {
    type StartInput = CreateContactInput;

    fn flow_type(&self) -> &'static str {
        "RustCloseCreateContact"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.write).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreateContactFlow::new(client.create_contact())?)
}

#[test]
fn retries_and_returns_create_contact() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("createContact")?;
    let client = provider.client()?;
    let result: Contact = support::read_once(
        || CreateContactFlow::new(client.create_contact()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
