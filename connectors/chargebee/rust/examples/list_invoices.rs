// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_chargebee::{
    Client, InvoicePage, ListInvoicesInput, ListInvoicesOperation, new_list_invoices_step,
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
// dex:explanation text:"Return the listInvoices result."
struct ReturnInvoicePage;

impl Step for ReturnInvoicePage {
    type Input = QueryResult<Option<InvoicePage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListInvoicesFlow {
    query: QueryStep<ListInvoicesInput, ListInvoicesOperation>,
    complete: ReturnInvoicePage,
}

impl ListInvoicesFlow {
    fn new(operation: ListInvoicesOperation) -> Result<Self, ValidationError> {
        let complete = ReturnInvoicePage;
        let config = QueryStepConfig::new(
            "ListInvoices",
            StepAnnotations::new("chargebee", "Chargebee", "List a page of invoice metadata."),
            operation,
            ConnectionRef::new("chargebee", CONNECTION_NAME),
            |input: &ListInvoicesInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_invoices_step(config)?,
            complete,
        })
    }
}

impl Flow for ListInvoicesFlow {
    type StartInput = ListInvoicesInput;

    fn flow_type(&self) -> &'static str {
        "RustChargebeeListInvoices"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListInvoicesFlow::new(client.list_invoices())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("listInvoices")?;
    let client = fixture.client()?;
    let result: InvoicePage = support::read_once(
        || ListInvoicesFlow::new(client.list_invoices()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
