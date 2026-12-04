// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_chargebee::{
    Client, CustomerPage, ListCustomersInput, ListCustomersOperation, new_list_customers_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "chargebee";

// dex:group group-id:chargebee group-label:"Chargebee"
// dex:explanation text:"Return the listCustomers result."
struct ReturnCustomerPage;

impl Step for ReturnCustomerPage {
    type Input = QueryResult<Option<CustomerPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListCustomersFlow {
    query: QueryStep<ListCustomersInput, ListCustomersOperation>,
    complete: ReturnCustomerPage,
}

impl ListCustomersFlow {
    fn new(operation: ListCustomersOperation) -> Result<Self, ValidationError> {
        let complete = ReturnCustomerPage;
        let config = QueryStepConfig::new(
            "ListCustomers",
            StepAnnotations::new(
                "chargebee",
                "Chargebee",
                "List a page of customer metadata.",
            ),
            operation,
            ConnectionRef::new("chargebee", CONNECTION_NAME),
            |input: &ListCustomersInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_customers_step(config)?,
            complete,
        })
    }
}

impl Flow for ListCustomersFlow {
    type StartInput = ListCustomersInput;

    fn flow_type(&self) -> &'static str {
        "RustChargebeeListCustomers"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListCustomersFlow::new(client.list_customers())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("listCustomers")?;
    let client = fixture.client()?;
    let result: CustomerPage = support::read_once(
        || ListCustomersFlow::new(client.list_customers()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
