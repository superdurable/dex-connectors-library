// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, GetInboxThreadEmailInput, GetInboxThreadEmailOperation, InboxThreadEmail,
    new_get_inbox_thread_email_step,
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

// dex:group group-id:get-inbox-thread-email group-label:"Get inbox thread email"
// dex:explanation text:"Return the InboxThreadEmail result."
struct ReturnInboxThreadEmail;

impl Step for ReturnInboxThreadEmail {
    type Input = QueryResult<Option<InboxThreadEmail>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetInboxThreadEmailFlow {
    query: QueryStep<GetInboxThreadEmailInput, GetInboxThreadEmailOperation>,
    complete: ReturnInboxThreadEmail,
}

impl GetInboxThreadEmailFlow {
    fn new(operation: GetInboxThreadEmailOperation) -> Result<Self, ValidationError> {
        let complete = ReturnInboxThreadEmail;
        let config = QueryStepConfig::new(
            "GetInboxThreadEmail",
            StepAnnotations::new(
                "get-inbox-thread-email",
                "Get inbox thread email",
                "Get inbox thread email from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &GetInboxThreadEmailInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_inbox_thread_email_step(config)?,
            complete,
        })
    }
}

impl Flow for GetInboxThreadEmailFlow {
    type StartInput = GetInboxThreadEmailInput;

    fn flow_type(&self) -> &'static str {
        "RustResendGetInboxThreadEmail"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetInboxThreadEmailFlow::new(
        client.get_inbox_thread_email(),
    )?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, InboxThreadEmail>("getInboxThreadEmail", |client| {
        GetInboxThreadEmailFlow::new(client.get_inbox_thread_email())
    })
}
