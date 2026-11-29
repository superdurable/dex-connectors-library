// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, ContactImport, GetContactImportInput, GetContactImportOperation,
    new_get_contact_import_step,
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

// dex:group group-id:get-contact-import group-label:"Get contact import"
// dex:explanation text:"Return the ContactImport result."
struct ReturnContactImport;

impl Step for ReturnContactImport {
    type Input = QueryResult<Option<ContactImport>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetContactImportFlow {
    query: QueryStep<GetContactImportInput, GetContactImportOperation>,
    complete: ReturnContactImport,
}

impl GetContactImportFlow {
    fn new(operation: GetContactImportOperation) -> Result<Self, ValidationError> {
        let complete = ReturnContactImport;
        let config = QueryStepConfig::new(
            "GetContactImport",
            StepAnnotations::new(
                "get-contact-import",
                "Get contact import",
                "Get contact import from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &GetContactImportInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_contact_import_step(config)?,
            complete,
        })
    }
}

impl Flow for GetContactImportFlow {
    type StartInput = GetContactImportInput;

    fn flow_type(&self) -> &'static str {
        "RustResendGetContactImport"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetContactImportFlow::new(client.get_contact_import())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, ContactImport>("getContactImport", |client| {
        GetContactImportFlow::new(client.get_contact_import())
    })
}
