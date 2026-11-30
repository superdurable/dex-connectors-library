// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_close::{
    Client, Contact, UpdateContactInput, UpdateContactOperation, new_update_contact_step,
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
// dex:explanation text:"Return the updated Close record."
struct ReturnUpdatedRecord;

impl Step for ReturnUpdatedRecord {
    type Input = MutationResult<Option<Contact>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdateContactFlow {
    replacement: MutationStep<UpdateContactInput, UpdateContactOperation>,
    complete: ReturnUpdatedRecord,
}

impl UpdateContactFlow {
    fn new(operation: UpdateContactOperation) -> Result<Self, ValidationError> {
        let complete = ReturnUpdatedRecord;
        let config = MutationStepConfig::new(
            "UpdateContact",
            StepAnnotations::new(
                "close",
                "Close",
                "Replace the selected Close contact fields.",
            ),
            operation,
            ConnectionRef::new("close", CONNECTION_NAME),
            |input: &UpdateContactInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            replacement: new_update_contact_step(config)?,
            complete,
        })
    }
}

impl Flow for UpdateContactFlow {
    type StartInput = UpdateContactInput;

    fn flow_type(&self) -> &'static str {
        "RustCloseUpdateContact"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.replacement).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdateContactFlow::new(client.update_contact())?)
}

#[test]
fn retries_and_returns_update_contact() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("updateContact")?;
    let client = provider.client()?;
    let result: Contact = support::read_once(
        || UpdateContactFlow::new(client.update_contact()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
