// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, InboxThreadEmailPage, ListInboxThreadEmailsInput, ListInboxThreadEmailsOperation,
    new_list_inbox_thread_emails_step,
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

// dex:group group-id:list-inbox-thread-emails group-label:"List inbox thread emails"
// dex:explanation text:"Return the InboxThreadEmailPage result."
struct ReturnInboxThreadEmailPage;

impl Step for ReturnInboxThreadEmailPage {
    type Input = QueryResult<Option<InboxThreadEmailPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListInboxThreadEmailsFlow {
    query: QueryStep<ListInboxThreadEmailsInput, ListInboxThreadEmailsOperation>,
    complete: ReturnInboxThreadEmailPage,
}

impl ListInboxThreadEmailsFlow {
    fn new(operation: ListInboxThreadEmailsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnInboxThreadEmailPage;
        let config = QueryStepConfig::new(
            "ListInboxThreadEmails",
            StepAnnotations::new(
                "list-inbox-thread-emails",
                "List inbox thread emails",
                "List inbox thread emails from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ListInboxThreadEmailsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_inbox_thread_emails_step(config)?,
            complete,
        })
    }
}

impl Flow for ListInboxThreadEmailsFlow {
    type StartInput = ListInboxThreadEmailsInput;

    fn flow_type(&self) -> &'static str {
        "RustResendListInboxThreadEmails"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListInboxThreadEmailsFlow::new(
        client.list_inbox_thread_emails(),
    )?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, InboxThreadEmailPage>("listInboxThreadEmails", |client| {
        ListInboxThreadEmailsFlow::new(client.list_inbox_thread_emails())
    })
}
