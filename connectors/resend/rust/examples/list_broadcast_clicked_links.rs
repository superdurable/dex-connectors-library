// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    BroadcastClickedLinkPage, Client, ListBroadcastClickedLinksInput,
    ListBroadcastClickedLinksOperation, new_list_broadcast_clicked_links_step,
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

// dex:group group-id:list-broadcast-clicked-links group-label:"List broadcast clicked links"
// dex:explanation text:"Return the BroadcastClickedLinkPage result."
struct ReturnBroadcastClickedLinkPage;

impl Step for ReturnBroadcastClickedLinkPage {
    type Input = QueryResult<Option<BroadcastClickedLinkPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListBroadcastClickedLinksFlow {
    query: QueryStep<ListBroadcastClickedLinksInput, ListBroadcastClickedLinksOperation>,
    complete: ReturnBroadcastClickedLinkPage,
}

impl ListBroadcastClickedLinksFlow {
    fn new(operation: ListBroadcastClickedLinksOperation) -> Result<Self, ValidationError> {
        let complete = ReturnBroadcastClickedLinkPage;
        let config = QueryStepConfig::new(
            "ListBroadcastClickedLinks",
            StepAnnotations::new(
                "list-broadcast-clicked-links",
                "List broadcast clicked links",
                "List broadcast clicked links from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ListBroadcastClickedLinksInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_broadcast_clicked_links_step(config)?,
            complete,
        })
    }
}

impl Flow for ListBroadcastClickedLinksFlow {
    type StartInput = ListBroadcastClickedLinksInput;

    fn flow_type(&self) -> &'static str {
        "RustResendListBroadcastClickedLinks"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListBroadcastClickedLinksFlow::new(
        client.list_broadcast_clicked_links(),
    )?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, BroadcastClickedLinkPage>(
        "listBroadcastClickedLinks",
        |client| ListBroadcastClickedLinksFlow::new(client.list_broadcast_clicked_links()),
    )
}
