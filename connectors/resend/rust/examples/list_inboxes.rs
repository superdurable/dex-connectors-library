// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, InboxPage, ListInboxesInput, ListInboxesOperation, new_list_inboxes_step,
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

// dex:group group-id:list-inboxes group-label:"List inboxes"
// dex:explanation text:"Return the InboxPage result."
struct ReturnInboxPage;

impl Step for ReturnInboxPage {
    type Input = QueryResult<Option<InboxPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListInboxesFlow {
    query: QueryStep<ListInboxesInput, ListInboxesOperation>,
    complete: ReturnInboxPage,
}

impl ListInboxesFlow {
    fn new(operation: ListInboxesOperation) -> Result<Self, ValidationError> {
        let complete = ReturnInboxPage;
        let config = QueryStepConfig::new(
            "ListInboxes",
            StepAnnotations::new("list-inboxes", "List inboxes", "List inboxes from Resend."),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ListInboxesInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_inboxes_step(config)?,
            complete,
        })
    }
}

impl Flow for ListInboxesFlow {
    type StartInput = ListInboxesInput;

    fn flow_type(&self) -> &'static str {
        "RustResendListInboxes"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListInboxesFlow::new(client.list_inboxes())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, InboxPage>("listInboxes", |client| {
        ListInboxesFlow::new(client.list_inboxes())
    })
}
