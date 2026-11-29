// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_freshbooks::{
    Client, GetInvoiceInput, GetInvoiceOperation, Invoice, new_get_invoice_step,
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
struct ReturnInvoice;

impl Step for ReturnInvoice {
    type Input = QueryResult<Option<Invoice>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetInvoiceFlow {
    query: QueryStep<GetInvoiceInput, GetInvoiceOperation>,
    complete: ReturnInvoice,
}

impl GetInvoiceFlow {
    fn new(operation: GetInvoiceOperation) -> Result<Self, ValidationError> {
        let complete = ReturnInvoice;
        let config = QueryStepConfig::new(
            "GetInvoice",
            StepAnnotations::new(
                "invoices",
                "Invoices",
                "Read one invoice in the accounting account.",
            ),
            operation,
            ConnectionRef::new("freshbooks", CONNECTION_NAME),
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
        "RustFreshBooksGetInvoice"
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
fn refreshes_and_retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::FreshBooksFixture::new("GetInvoice")?;
    let client = fixture.client()?;
    let result: Invoice = support::read_once(
        || GetInvoiceFlow::new(client.get_invoice()),
        GetInvoiceInput {
            account_id: "KAG77".into(),
            invoice_id: i64::MAX,
        },
    )?;
    let invoice = &result;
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
