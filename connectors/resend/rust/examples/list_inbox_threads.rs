// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, InboxThreadPage, ListInboxThreadsInput, ListInboxThreadsOperation,
    new_list_inbox_threads_step,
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

// dex:group group-id:list-inbox-threads group-label:"List inbox threads"
// dex:explanation text:"Return the InboxThreadPage result."
struct ReturnInboxThreadPage;

impl Step for ReturnInboxThreadPage {
    type Input = QueryResult<Option<InboxThreadPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListInboxThreadsFlow {
    query: QueryStep<ListInboxThreadsInput, ListInboxThreadsOperation>,
    complete: ReturnInboxThreadPage,
}

impl ListInboxThreadsFlow {
    fn new(operation: ListInboxThreadsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnInboxThreadPage;
        let config = QueryStepConfig::new(
            "ListInboxThreads",
            StepAnnotations::new(
                "list-inbox-threads",
                "List inbox threads",
                "List inbox threads from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ListInboxThreadsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_inbox_threads_step(config)?,
            complete,
        })
    }
}

impl Flow for ListInboxThreadsFlow {
    type StartInput = ListInboxThreadsInput;

    fn flow_type(&self) -> &'static str {
        "RustResendListInboxThreads"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListInboxThreadsFlow::new(client.list_inbox_threads())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, InboxThreadPage>("listInboxThreads", |client| {
        ListInboxThreadsFlow::new(client.list_inbox_threads())
    })
}
