// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, Contact, GetContactInput, GetContactOperation, new_get_contact_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "resend";

// dex:group group-id:get-contact group-label:"Read contact"
// dex:explanation text:"Return the Contact result."
struct ReturnContact;

impl Step for ReturnContact {
    type Input = QueryResult<Option<Contact>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetContactFlow {
    query: QueryStep<GetContactInput, GetContactOperation>,
    complete: ReturnContact,
}

impl GetContactFlow {
    fn new(operation: GetContactOperation) -> Result<Self, ValidationError> {
        let complete = ReturnContact;
        let config = QueryStepConfig::new(
            "GetContact",
            StepAnnotations::new(
                "get-contact",
                "Read contact",
                "Read one contact from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &GetContactInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_contact_step(config)?,
            complete,
        })
    }
}

impl Flow for GetContactFlow {
    type StartInput = GetContactInput;

    fn flow_type(&self) -> &'static str {
        "RustResendGetContact"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetContactFlow::new(client.get_contact())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, Contact>("getContact", |client| {
        GetContactFlow::new(client.get_contact())
    })
}
