// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_harvest::{
    Client, GetInvoiceInput, HarvestQuery, InvoiceRecord, new_get_invoice_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "harvest";

// dex:group group-id:harvest-read group-label:"Harvest records"
// dex:explanation text:"Return the selected invoice."
struct ReturnHarvestRead;

impl Step for ReturnHarvestRead {
    type Input = QueryResult<Option<InvoiceRecord>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetInvoiceFlow {
    query: QueryStep<GetInvoiceInput, HarvestQuery<GetInvoiceInput, InvoiceRecord>>,
    complete: ReturnHarvestRead,
}

impl GetInvoiceFlow {
    fn new(
        operation: HarvestQuery<GetInvoiceInput, InvoiceRecord>,
    ) -> Result<Self, ValidationError> {
        let complete = ReturnHarvestRead;
        let config = QueryStepConfig::new(
            "GetInvoice",
            StepAnnotations::new(
                "harvest-read",
                "Harvest records",
                "Read the selected record from invoices.",
            ),
            operation,
            ConnectionRef::new("harvest", CONNECTION_NAME),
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
        "RustHarvestGetInvoice"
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
fn retries_and_returns_the_recorded_result() -> Result<(), Box<dyn Error>> {
    support::fixture::verify::<_, InvoiceRecord>("getInvoice", |client| {
        GetInvoiceFlow::new(client.get_invoice())
    })
}
