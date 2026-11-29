// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, InboxDraftPage, ListInboxDraftsInput, ListInboxDraftsOperation,
    new_list_inbox_drafts_step,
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

// dex:group group-id:list-inbox-drafts group-label:"List inbox drafts"
// dex:explanation text:"Return the InboxDraftPage result."
struct ReturnInboxDraftPage;

impl Step for ReturnInboxDraftPage {
    type Input = QueryResult<Option<InboxDraftPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListInboxDraftsFlow {
    query: QueryStep<ListInboxDraftsInput, ListInboxDraftsOperation>,
    complete: ReturnInboxDraftPage,
}

impl ListInboxDraftsFlow {
    fn new(operation: ListInboxDraftsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnInboxDraftPage;
        let config = QueryStepConfig::new(
            "ListInboxDrafts",
            StepAnnotations::new(
                "list-inbox-drafts",
                "List inbox drafts",
                "List inbox drafts from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ListInboxDraftsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_inbox_drafts_step(config)?,
            complete,
        })
    }
}

impl Flow for ListInboxDraftsFlow {
    type StartInput = ListInboxDraftsInput;

    fn flow_type(&self) -> &'static str {
        "RustResendListInboxDrafts"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListInboxDraftsFlow::new(client.list_inbox_drafts())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, InboxDraftPage>("listInboxDrafts", |client| {
        ListInboxDraftsFlow::new(client.list_inbox_drafts())
    })
}
