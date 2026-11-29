// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, InboxThreadPage, SearchInboxThreadsInput, SearchInboxThreadsOperation,
    new_search_inbox_threads_step,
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

// dex:group group-id:search-inbox-threads group-label:"Search inbox threads"
// dex:explanation text:"Return the InboxThreadPage result."
struct ReturnInboxThreadPage;

impl Step for ReturnInboxThreadPage {
    type Input = QueryResult<Option<InboxThreadPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct SearchInboxThreadsFlow {
    query: QueryStep<SearchInboxThreadsInput, SearchInboxThreadsOperation>,
    complete: ReturnInboxThreadPage,
}

impl SearchInboxThreadsFlow {
    fn new(operation: SearchInboxThreadsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnInboxThreadPage;
        let config = QueryStepConfig::new(
            "SearchInboxThreads",
            StepAnnotations::new(
                "search-inbox-threads",
                "Search inbox threads",
                "Search inbox threads from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &SearchInboxThreadsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_search_inbox_threads_step(config)?,
            complete,
        })
    }
}

impl Flow for SearchInboxThreadsFlow {
    type StartInput = SearchInboxThreadsInput;

    fn flow_type(&self) -> &'static str {
        "RustResendSearchInboxThreads"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SearchInboxThreadsFlow::new(client.search_inbox_threads())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, InboxThreadPage>("searchInboxThreads", |client| {
        SearchInboxThreadsFlow::new(client.search_inbox_threads())
    })
}
