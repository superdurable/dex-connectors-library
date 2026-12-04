// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_harvest::{
    Client, DeleteInvoiceInput, DeletedInvoice, HarvestDelete, new_delete_invoice_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "harvest";

// dex:group group-id:harvest-delete group-label:"Harvest deletion"
// dex:explanation text:"Return the deleted Harvest resource ID."
struct ReturnDeletedID;

impl Step for ReturnDeletedID {
    type Input = MutationResult<Option<DeletedInvoice>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct DeleteInvoiceFlow {
    deletion: MutationStep<DeleteInvoiceInput, HarvestDelete<DeleteInvoiceInput, DeletedInvoice>>,
    complete: ReturnDeletedID,
}

impl DeleteInvoiceFlow {
    fn new(
        operation: HarvestDelete<DeleteInvoiceInput, DeletedInvoice>,
    ) -> Result<Self, ValidationError> {
        let complete = ReturnDeletedID;
        let config = MutationStepConfig::new(
            "DeleteInvoice",
            StepAnnotations::new(
                "harvest-delete",
                "Harvest deletion",
                "Delete the selected Harvest invoice.",
            ),
            operation,
            ConnectionRef::new("harvest", CONNECTION_NAME),
            |input: &DeleteInvoiceInput| input.clone(),
            BTreeMap::from([("deleted".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            deletion: new_delete_invoice_step(config)?,
            complete,
        })
    }
}

impl Flow for DeleteInvoiceFlow {
    type StartInput = DeleteInvoiceInput;

    fn flow_type(&self) -> &'static str {
        "RustHarvestDeleteInvoice"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.deletion).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DeleteInvoiceFlow::new(client.delete_invoice())?)
}

#[test]
fn retries_and_returns_the_recorded_result() -> Result<(), Box<dyn Error>> {
    support::fixture::verify::<_, DeletedInvoice>("deleteInvoice", |client| {
        DeleteInvoiceFlow::new(client.delete_invoice())
    })
}
