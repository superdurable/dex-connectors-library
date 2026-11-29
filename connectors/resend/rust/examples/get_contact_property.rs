// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, ContactProperty, GetContactPropertyInput, GetContactPropertyOperation,
    new_get_contact_property_step,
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

// dex:group group-id:get-contact-property group-label:"Get contact property"
// dex:explanation text:"Return the ContactProperty result."
struct ReturnContactProperty;

impl Step for ReturnContactProperty {
    type Input = QueryResult<Option<ContactProperty>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetContactPropertyFlow {
    query: QueryStep<GetContactPropertyInput, GetContactPropertyOperation>,
    complete: ReturnContactProperty,
}

impl GetContactPropertyFlow {
    fn new(operation: GetContactPropertyOperation) -> Result<Self, ValidationError> {
        let complete = ReturnContactProperty;
        let config = QueryStepConfig::new(
            "GetContactProperty",
            StepAnnotations::new(
                "get-contact-property",
                "Get contact property",
                "Get contact property from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &GetContactPropertyInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_contact_property_step(config)?,
            complete,
        })
    }
}

impl Flow for GetContactPropertyFlow {
    type StartInput = GetContactPropertyInput;

    fn flow_type(&self) -> &'static str {
        "RustResendGetContactProperty"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetContactPropertyFlow::new(client.get_contact_property())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, ContactProperty>("getContactProperty", |client| {
        GetContactPropertyFlow::new(client.get_contact_property())
    })
}
