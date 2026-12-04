// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_chargebee::{
    Client, GetInvoiceInput, GetInvoiceOperation, InvoiceStatus, new_get_invoice_step,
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
// dex:explanation text:"Return the getInvoice result."
struct ReturnInvoiceStatus;

impl Step for ReturnInvoiceStatus {
    type Input = QueryResult<Option<InvoiceStatus>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetInvoiceFlow {
    query: QueryStep<GetInvoiceInput, GetInvoiceOperation>,
    complete: ReturnInvoiceStatus,
}

impl GetInvoiceFlow {
    fn new(operation: GetInvoiceOperation) -> Result<Self, ValidationError> {
        let complete = ReturnInvoiceStatus;
        let config = QueryStepConfig::new(
            "GetInvoice",
            StepAnnotations::new(
                "chargebee",
                "Chargebee",
                "Read one invoice by its Chargebee ID.",
            ),
            operation,
            ConnectionRef::new("chargebee", CONNECTION_NAME),
            |input: &GetInvoiceInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_invoice_step(config)?,
            complete,
        })
    }
}

impl Flow for GetInvoiceFlow {
    type StartInput = GetInvoiceInput;

    fn flow_type(&self) -> &'static str {
        "RustChargebeeGetInvoice"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetInvoiceFlow::new(client.get_invoice())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getInvoice")?;
    let client = fixture.client()?;
    let result: InvoiceStatus = support::read_once(
        || GetInvoiceFlow::new(client.get_invoice()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
