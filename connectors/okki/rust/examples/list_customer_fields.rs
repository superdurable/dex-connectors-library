// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_okki::{
    Client, CustomerFields, ListCustomerFieldsInput, ListCustomerFieldsOperation,
    new_list_customer_fields_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "okki";

// dex:group group-id:fields group-label:"CustomerFields"
// dex:explanation text:"Return the field IDs, labels and types."
struct ReturnCustomerFields;

impl Step for ReturnCustomerFields {
    type Input = QueryResult<Option<CustomerFields>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListCustomerFieldsFlow {
    query: QueryStep<ListCustomerFieldsInput, ListCustomerFieldsOperation>,
    complete: ReturnCustomerFields,
}

impl ListCustomerFieldsFlow {
    fn new(operation: ListCustomerFieldsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnCustomerFields;
        let config = QueryStepConfig::new(
            "ListCustomerFields",
            StepAnnotations::new(
                "fields",
                "CustomerFields",
                "List the customer field definitions in OKKI.",
            ),
            operation,
            ConnectionRef::new("okki", CONNECTION_NAME),
            |input: &ListCustomerFieldsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_customer_fields_step(config)?,
            complete,
        })
    }
}

impl Flow for ListCustomerFieldsFlow {
    type StartInput = ListCustomerFieldsInput;

    fn flow_type(&self) -> &'static str {
        "RustOkkiListCustomerFields"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListCustomerFieldsFlow::new(client.list_customer_fields())?)
}
#[test]
fn refreshes_and_retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::OkkiFixture::new()?;
    let client = fixture.client()?;
    let result: CustomerFields = support::read_once(
        || ListCustomerFieldsFlow::new(client.list_customer_fields()),
        ListCustomerFieldsInput::default(),
    )?;
    assert_eq!(result.fields.len(), 1);
    assert_eq!(result.fields[0].id, "9223372036854775807123");
    assert_eq!(result.fields[0].name, "阶段");
    assert_eq!(result.fields[0].field_type, 7);
    fixture.verify_renewal()?;
    Ok(())
}
