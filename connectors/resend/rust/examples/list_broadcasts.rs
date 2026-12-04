// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    BroadcastPage, Client, ListBroadcastsInput, ListBroadcastsOperation, new_list_broadcasts_step,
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

// dex:group group-id:list-broadcasts group-label:"List broadcasts"
// dex:explanation text:"Return the BroadcastPage result."
struct ReturnBroadcastPage;

impl Step for ReturnBroadcastPage {
    type Input = QueryResult<Option<BroadcastPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListBroadcastsFlow {
    query: QueryStep<ListBroadcastsInput, ListBroadcastsOperation>,
    complete: ReturnBroadcastPage,
}

impl ListBroadcastsFlow {
    fn new(operation: ListBroadcastsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnBroadcastPage;
        let config = QueryStepConfig::new(
            "ListBroadcasts",
            StepAnnotations::new(
                "list-broadcasts",
                "List broadcasts",
                "List broadcasts from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ListBroadcastsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_broadcasts_step(config)?,
            complete,
        })
    }
}

impl Flow for ListBroadcastsFlow {
    type StartInput = ListBroadcastsInput;

    fn flow_type(&self) -> &'static str {
        "RustResendListBroadcasts"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListBroadcastsFlow::new(client.list_broadcasts())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, BroadcastPage>("listBroadcasts", |client| {
        ListBroadcastsFlow::new(client.list_broadcasts())
    })
}
