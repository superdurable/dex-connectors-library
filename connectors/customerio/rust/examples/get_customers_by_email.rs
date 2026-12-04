// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_customerio::{
    Client, CustomerLookupPage, GetCustomersByEmailInput, GetCustomersByEmailOperation,
    new_get_customers_by_email_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "customerio";

/// Start input for the Customer.io query.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct GetCustomersByEmailRequest {
    email: String,
}

// dex:group group-id:customerio group-label:"Customerio"
// dex:explanation text:"Complete the Flow with the selected Customerio result."
struct CompleteGetCustomersByEmail;

impl Step for CompleteGetCustomersByEmail {
    type Input = QueryResult<Option<CustomerLookupPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:customerio group-label:"Customerio"
// dex:explanation text:"Look up workspace customer IDs by email."
struct PrepareGetCustomersByEmail {
    query: Arc<QueryStep<GetCustomersByEmailInput, GetCustomersByEmailOperation>>,
}
impl Step for PrepareGetCustomersByEmail {
    type Input = GetCustomersByEmailRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let query_input = GetCustomersByEmailInput { email: input.email };
        Ok(StepDecision::go_to::<
            QueryStep<GetCustomersByEmailInput, GetCustomersByEmailOperation>,
        >(&self.query, query_input))
    }
}

struct GetCustomersByEmailFlow {
    start: PrepareGetCustomersByEmail,
    query: Arc<QueryStep<GetCustomersByEmailInput, GetCustomersByEmailOperation>>,
    complete: CompleteGetCustomersByEmail,
}

impl GetCustomersByEmailFlow {
    fn new(operation: GetCustomersByEmailOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetCustomersByEmail;
        let config = QueryStepConfig::new(
            "GetCustomersByEmail",
            StepAnnotations::new(
                "customerio",
                "GetCustomersByEmail",
                "Look up workspace customer IDs by email.",
            ),
            operation,
            ConnectionRef::new("customerio", CONNECTION_NAME),
            |input: &GetCustomersByEmailInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_customers_by_email_step(config)?);
        Ok(Self {
            start: PrepareGetCustomersByEmail {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetCustomersByEmailFlow {
    type StartInput = GetCustomersByEmailRequest;

    fn flow_type(&self) -> &'static str {
        "RustCustomerioGetCustomersByEmail"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetCustomersByEmailInput, GetCustomersByEmailOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetCustomersByEmailFlow::new(
        client.get_customers_by_email(),
    )?)
}

#[test]
fn retries_and_returns_get_customers_by_email() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::AppApi::start("getCustomersByEmail")?;
    let client = provider.client()?;
    let result: CustomerLookupPage = support::read_once(
        || GetCustomersByEmailFlow::new(client.get_customers_by_email()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
