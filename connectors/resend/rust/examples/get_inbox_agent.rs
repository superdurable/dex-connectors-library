// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, GetInboxAgentInput, GetInboxAgentOperation, InboxAgentSettings,
    new_get_inbox_agent_step,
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

// dex:group group-id:get-inbox-agent group-label:"Get inbox agent"
// dex:explanation text:"Return the InboxAgentSettings result."
struct ReturnInboxAgentSettings;

impl Step for ReturnInboxAgentSettings {
    type Input = QueryResult<Option<InboxAgentSettings>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetInboxAgentFlow {
    query: QueryStep<GetInboxAgentInput, GetInboxAgentOperation>,
    complete: ReturnInboxAgentSettings,
}

impl GetInboxAgentFlow {
    fn new(operation: GetInboxAgentOperation) -> Result<Self, ValidationError> {
        let complete = ReturnInboxAgentSettings;
        let config = QueryStepConfig::new(
            "GetInboxAgent",
            StepAnnotations::new(
                "get-inbox-agent",
                "Get inbox agent",
                "Get inbox agent from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &GetInboxAgentInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_inbox_agent_step(config)?,
            complete,
        })
    }
}

impl Flow for GetInboxAgentFlow {
    type StartInput = GetInboxAgentInput;

    fn flow_type(&self) -> &'static str {
        "RustResendGetInboxAgent"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetInboxAgentFlow::new(client.get_inbox_agent())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, InboxAgentSettings>("getInboxAgent", |client| {
        GetInboxAgentFlow::new(client.get_inbox_agent())
    })
}
