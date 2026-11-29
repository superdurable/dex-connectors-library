// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, GetInboxThreadInput, GetInboxThreadOperation, InboxThreadReference,
    new_get_inbox_thread_step,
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

// dex:group group-id:get-inbox-thread group-label:"Get inbox thread"
// dex:explanation text:"Return the InboxThreadReference result."
struct ReturnInboxThreadReference;

impl Step for ReturnInboxThreadReference {
    type Input = QueryResult<Option<InboxThreadReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetInboxThreadFlow {
    query: QueryStep<GetInboxThreadInput, GetInboxThreadOperation>,
    complete: ReturnInboxThreadReference,
}

impl GetInboxThreadFlow {
    fn new(operation: GetInboxThreadOperation) -> Result<Self, ValidationError> {
        let complete = ReturnInboxThreadReference;
        let config = QueryStepConfig::new(
            "GetInboxThread",
            StepAnnotations::new(
                "get-inbox-thread",
                "Get inbox thread",
                "Get inbox thread from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &GetInboxThreadInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_inbox_thread_step(config)?,
            complete,
        })
    }
}

impl Flow for GetInboxThreadFlow {
    type StartInput = GetInboxThreadInput;

    fn flow_type(&self) -> &'static str {
        "RustResendGetInboxThread"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetInboxThreadFlow::new(client.get_inbox_thread())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, InboxThreadReference>("getInboxThread", |client| {
        GetInboxThreadFlow::new(client.get_inbox_thread())
    })
}
