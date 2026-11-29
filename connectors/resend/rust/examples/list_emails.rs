// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, EmailPage, ListEmailsInput, ListEmailsOperation, new_list_emails_step,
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

// dex:group group-id:list-emails group-label:"List emails"
// dex:explanation text:"Return the EmailPage result."
struct ReturnEmailPage;

impl Step for ReturnEmailPage {
    type Input = QueryResult<Option<EmailPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListEmailsFlow {
    query: QueryStep<ListEmailsInput, ListEmailsOperation>,
    complete: ReturnEmailPage,
}

impl ListEmailsFlow {
    fn new(operation: ListEmailsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnEmailPage;
        let config = QueryStepConfig::new(
            "ListEmails",
            StepAnnotations::new("list-emails", "List emails", "List emails from Resend."),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ListEmailsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_emails_step(config)?,
            complete,
        })
    }
}

impl Flow for ListEmailsFlow {
    type StartInput = ListEmailsInput;

    fn flow_type(&self) -> &'static str {
        "RustResendListEmails"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListEmailsFlow::new(client.list_emails())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, EmailPage>("listEmails", |client| {
        ListEmailsFlow::new(client.list_emails())
    })
}
