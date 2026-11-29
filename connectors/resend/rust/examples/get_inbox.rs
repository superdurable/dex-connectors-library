// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{Client, GetInboxInput, GetInboxOperation, Inbox, new_get_inbox_step};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "resend";

// dex:group group-id:get-inbox group-label:"Get inbox"
// dex:explanation text:"Return the Inbox result."
struct ReturnInbox;

impl Step for ReturnInbox {
    type Input = QueryResult<Option<Inbox>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetInboxFlow {
    query: QueryStep<GetInboxInput, GetInboxOperation>,
    complete: ReturnInbox,
}

impl GetInboxFlow {
    fn new(operation: GetInboxOperation) -> Result<Self, ValidationError> {
        let complete = ReturnInbox;
        let config = QueryStepConfig::new(
            "GetInbox",
            StepAnnotations::new("get-inbox", "Get inbox", "Get inbox from Resend."),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &GetInboxInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_inbox_step(config)?,
            complete,
        })
    }
}

impl Flow for GetInboxFlow {
    type StartInput = GetInboxInput;

    fn flow_type(&self) -> &'static str {
        "RustResendGetInbox"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetInboxFlow::new(client.get_inbox())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, Inbox>("getInbox", |client| {
        GetInboxFlow::new(client.get_inbox())
    })
}
