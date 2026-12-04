// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    BroadcastRecipientPage, Client, ListBroadcastRecipientsInput, ListBroadcastRecipientsOperation,
    new_list_broadcast_recipients_step,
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

// dex:group group-id:list-broadcast-recipients group-label:"List broadcast recipients"
// dex:explanation text:"Return the BroadcastRecipientPage result."
struct ReturnBroadcastRecipientPage;

impl Step for ReturnBroadcastRecipientPage {
    type Input = QueryResult<Option<BroadcastRecipientPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListBroadcastRecipientsFlow {
    query: QueryStep<ListBroadcastRecipientsInput, ListBroadcastRecipientsOperation>,
    complete: ReturnBroadcastRecipientPage,
}

impl ListBroadcastRecipientsFlow {
    fn new(operation: ListBroadcastRecipientsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnBroadcastRecipientPage;
        let config = QueryStepConfig::new(
            "ListBroadcastRecipients",
            StepAnnotations::new(
                "list-broadcast-recipients",
                "List broadcast recipients",
                "List broadcast recipients from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ListBroadcastRecipientsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_broadcast_recipients_step(config)?,
            complete,
        })
    }
}

impl Flow for ListBroadcastRecipientsFlow {
    type StartInput = ListBroadcastRecipientsInput;

    fn flow_type(&self) -> &'static str {
        "RustResendListBroadcastRecipients"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListBroadcastRecipientsFlow::new(
        client.list_broadcast_recipients(),
    )?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, BroadcastRecipientPage>(
        "listBroadcastRecipients",
        |client| ListBroadcastRecipientsFlow::new(client.list_broadcast_recipients()),
    )
}
