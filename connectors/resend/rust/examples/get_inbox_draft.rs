// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, GetInboxDraftInput, GetInboxDraftOperation, InboxDraft, new_get_inbox_draft_step,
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

// dex:group group-id:get-inbox-draft group-label:"Get inbox draft"
// dex:explanation text:"Return the InboxDraft result."
struct ReturnInboxDraft;

impl Step for ReturnInboxDraft {
    type Input = QueryResult<Option<InboxDraft>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetInboxDraftFlow {
    query: QueryStep<GetInboxDraftInput, GetInboxDraftOperation>,
    complete: ReturnInboxDraft,
}

impl GetInboxDraftFlow {
    fn new(operation: GetInboxDraftOperation) -> Result<Self, ValidationError> {
        let complete = ReturnInboxDraft;
        let config = QueryStepConfig::new(
            "GetInboxDraft",
            StepAnnotations::new(
                "get-inbox-draft",
                "Get inbox draft",
                "Get inbox draft from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &GetInboxDraftInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_inbox_draft_step(config)?,
            complete,
        })
    }
}

impl Flow for GetInboxDraftFlow {
    type StartInput = GetInboxDraftInput;

    fn flow_type(&self) -> &'static str {
        "RustResendGetInboxDraft"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetInboxDraftFlow::new(client.get_inbox_draft())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, InboxDraft>("getInboxDraft", |client| {
        GetInboxDraftFlow::new(client.get_inbox_draft())
    })
}
