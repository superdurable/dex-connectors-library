// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, ListReceivedEmailsInput, ListReceivedEmailsOperation, ReceivedEmailPage,
    new_list_received_emails_step,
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

// dex:group group-id:list-received-emails group-label:"List received emails"
// dex:explanation text:"Return the ReceivedEmailPage result."
struct ReturnReceivedEmailPage;

impl Step for ReturnReceivedEmailPage {
    type Input = QueryResult<Option<ReceivedEmailPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListReceivedEmailsFlow {
    query: QueryStep<ListReceivedEmailsInput, ListReceivedEmailsOperation>,
    complete: ReturnReceivedEmailPage,
}

impl ListReceivedEmailsFlow {
    fn new(operation: ListReceivedEmailsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnReceivedEmailPage;
        let config = QueryStepConfig::new(
            "ListReceivedEmails",
            StepAnnotations::new(
                "list-received-emails",
                "List received emails",
                "List received emails from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ListReceivedEmailsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_received_emails_step(config)?,
            complete,
        })
    }
}

impl Flow for ListReceivedEmailsFlow {
    type StartInput = ListReceivedEmailsInput;

    fn flow_type(&self) -> &'static str {
        "RustResendListReceivedEmails"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListReceivedEmailsFlow::new(client.list_received_emails())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, ReceivedEmailPage>("listReceivedEmails", |client| {
        ListReceivedEmailsFlow::new(client.list_received_emails())
    })
}
