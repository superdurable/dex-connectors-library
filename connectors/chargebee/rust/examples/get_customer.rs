// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_chargebee::{
    Client, CustomerIdentity, GetCustomerInput, GetCustomerOperation, new_get_customer_step,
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
// dex:explanation text:"Return the getCustomer result."
struct ReturnCustomerIdentity;

impl Step for ReturnCustomerIdentity {
    type Input = QueryResult<Option<CustomerIdentity>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetCustomerFlow {
    query: QueryStep<GetCustomerInput, GetCustomerOperation>,
    complete: ReturnCustomerIdentity,
}

impl GetCustomerFlow {
    fn new(operation: GetCustomerOperation) -> Result<Self, ValidationError> {
        let complete = ReturnCustomerIdentity;
        let config = QueryStepConfig::new(
            "GetCustomer",
            StepAnnotations::new(
                "chargebee",
                "Chargebee",
                "Read one customer by its Chargebee ID.",
            ),
            operation,
            ConnectionRef::new("chargebee", CONNECTION_NAME),
            |input: &GetCustomerInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_customer_step(config)?,
            complete,
        })
    }
}

impl Flow for GetCustomerFlow {
    type StartInput = GetCustomerInput;

    fn flow_type(&self) -> &'static str {
        "RustChargebeeGetCustomer"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetCustomerFlow::new(client.get_customer())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getCustomer")?;
    let client = fixture.client()?;
    let result: CustomerIdentity = support::read_once(
        || GetCustomerFlow::new(client.get_customer()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
