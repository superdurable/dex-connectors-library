// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_meta_whatsapp_business::{
    Client, ListPhoneNumbersInput, ListPhoneNumbersOperation, PhoneNumbersPage,
    new_list_phone_numbers_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "whatsapp-business";

// dex:group group-id:whatsapp-business group-label:"WhatsApp Business"
// dex:explanation text:"Return the WhatsApp Business operation result."
struct ReturnRecord;

impl Step for ReturnRecord {
    type Input = QueryResult<Option<PhoneNumbersPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListPhoneNumbersFlow {
    query: QueryStep<ListPhoneNumbersInput, ListPhoneNumbersOperation>,
    complete: ReturnRecord,
}

impl ListPhoneNumbersFlow {
    fn new(operation: ListPhoneNumbersOperation) -> Result<Self, ValidationError> {
        let complete = ReturnRecord;
        let config = QueryStepConfig::new(
            "ListPhoneNumbers",
            StepAnnotations::new(
                "whatsapp-business",
                "WhatsApp Business",
                "Read one page of business phone numbers.",
            ),
            operation,
            ConnectionRef::new("whatsapp-business", CONNECTION_NAME),
            |input: &ListPhoneNumbersInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_phone_numbers_step(config)?,
            complete,
        })
    }
}

impl Flow for ListPhoneNumbersFlow {
    type StartInput = ListPhoneNumbersInput;

    fn flow_type(&self) -> &'static str {
        "RustWhatsAppListPhoneNumbers"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListPhoneNumbersFlow::new(client.list_phone_numbers())?)
}

#[test]
fn retries_and_returns_list_phone_numbers() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::WhatsAppApi::start("listPhoneNumbers-success")?;
    let client = provider.client()?;
    let result: PhoneNumbersPage = support::read_once(
        || ListPhoneNumbersFlow::new(client.list_phone_numbers()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
