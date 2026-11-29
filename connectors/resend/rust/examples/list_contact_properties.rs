// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, ContactPropertyPage, ListContactPropertiesInput, ListContactPropertiesOperation,
    new_list_contact_properties_step,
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

// dex:group group-id:list-contact-properties group-label:"List contact properties"
// dex:explanation text:"Return the ContactPropertyPage result."
struct ReturnContactPropertyPage;

impl Step for ReturnContactPropertyPage {
    type Input = QueryResult<Option<ContactPropertyPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListContactPropertiesFlow {
    query: QueryStep<ListContactPropertiesInput, ListContactPropertiesOperation>,
    complete: ReturnContactPropertyPage,
}

impl ListContactPropertiesFlow {
    fn new(operation: ListContactPropertiesOperation) -> Result<Self, ValidationError> {
        let complete = ReturnContactPropertyPage;
        let config = QueryStepConfig::new(
            "ListContactProperties",
            StepAnnotations::new(
                "list-contact-properties",
                "List contact properties",
                "List contact properties from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ListContactPropertiesInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_contact_properties_step(config)?,
            complete,
        })
    }
}

impl Flow for ListContactPropertiesFlow {
    type StartInput = ListContactPropertiesInput;

    fn flow_type(&self) -> &'static str {
        "RustResendListContactProperties"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListContactPropertiesFlow::new(
        client.list_contact_properties(),
    )?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, ContactPropertyPage>("listContactProperties", |client| {
        ListContactPropertiesFlow::new(client.list_contact_properties())
    })
}
