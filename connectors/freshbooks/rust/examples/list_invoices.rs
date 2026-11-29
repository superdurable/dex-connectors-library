// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_freshbooks::{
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

const CONNECTION_NAME: &str = "freshbooks";

// dex:group group-id:invoices group-label:"Invoices"
// dex:explanation text:"Return the selected invoice fields and their exact decimal amounts."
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
            StepAnnotations::new(
                "invoices",
                "Invoices",
                "Read one page of invoices in the accounting account.",
            ),
            operation,
            ConnectionRef::new("freshbooks", CONNECTION_NAME),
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
        "RustFreshBooksListInvoices"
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
fn refreshes_and_retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::FreshBooksFixture::new("ListInvoices")?;
    let client = fixture.client()?;
    let result: InvoicePage = support::read_once(
        || ListInvoicesFlow::new(client.list_invoices()),
        ListInvoicesInput {
            account_id: "KAG77".into(),
            page: 0,
        },
    )?;
    assert_eq!((result.page, result.page_count, result.total), (1, 3, 201));
    assert_eq!(result.invoices.len(), 1);
    let invoice = &result.invoices[0];
    assert_eq!(
        (
            invoice.account_id.as_str(),
            invoice.invoice_id,
            invoice.invoice_number.as_str()
        ),
        ("KAG77", i64::MAX, "0007")
    );
    assert_eq!(
        (
            invoice.amount.as_str(),
            invoice.currency_code.as_str(),
            invoice.payment_status.as_str()
        ),
        ("-000.314159265358979323846", "CAD", "paid")
    );
    fixture.verify_renewal()?;
    Ok(())
}
