// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, ContactImportPage, ListContactImportsInput, ListContactImportsOperation,
    new_list_contact_imports_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "resend";

// dex:group group-id:list-contact-imports group-label:"List contact imports"
// dex:explanation text:"Return the ContactImportPage result."
struct ReturnContactImportPage;

impl Step for ReturnContactImportPage {
    type Input = QueryResult<Option<ContactImportPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListContactImportsFlow {
    query: QueryStep<ListContactImportsInput, ListContactImportsOperation>,
    complete: ReturnContactImportPage,
}

impl ListContactImportsFlow {
    fn new(operation: ListContactImportsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnContactImportPage;
        let config = QueryStepConfig::new(
            "ListContactImports",
            StepAnnotations::new(
                "list-contact-imports",
                "List contact imports",
                "List contact imports from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ListContactImportsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_contact_imports_step(config)?,
            complete,
        })
    }
}

impl Flow for ListContactImportsFlow {
    type StartInput = ListContactImportsInput;

    fn flow_type(&self) -> &'static str {
        "RustResendListContactImports"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListContactImportsFlow::new(client.list_contact_imports())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, ContactImportPage>("listContactImports", |client| {
        ListContactImportsFlow::new(client.list_contact_imports())
    })
}
