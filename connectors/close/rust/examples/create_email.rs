// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_close::{
    Client, CreateEmailInput, CreateEmailOperation, EmailActivity, new_create_email_step,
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
    type Input = MutationResult<Option<EmailActivity>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CreateEmailFlow {
    write: MutationStep<CreateEmailInput, CreateEmailOperation>,
    complete: ReturnRecord,
}

impl CreateEmailFlow {
    fn new(operation: CreateEmailOperation) -> Result<Self, ValidationError> {
        let complete = ReturnRecord;
        let config = MutationStepConfig::new(
            "CreateEmail",
            StepAnnotations::new("close", "Close", "Create a Close email."),
            operation,
            ConnectionRef::new("close", CONNECTION_NAME),
            |input: &CreateEmailInput| input.clone(),
            BTreeMap::from([("created".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            write: new_create_email_step(config)?,
            complete,
        })
    }
}

impl Flow for CreateEmailFlow {
    type StartInput = CreateEmailInput;

    fn flow_type(&self) -> &'static str {
        "RustCloseCreateEmail"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.write).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreateEmailFlow::new(client.create_email())?)
}

#[test]
fn retries_and_returns_create_email() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("createEmail")?;
    let client = provider.client()?;
    let result: EmailActivity = support::read_once(
        || CreateEmailFlow::new(client.create_email()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
