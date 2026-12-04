// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, InboxAgentReference, UpdateInboxAgentInput, UpdateInboxAgentOperation,
    new_update_inbox_agent_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "resend";

// dex:group group-id:update-inbox-agent group-label:"Update inbox agent"
// dex:explanation text:"Return the InboxAgentReference result."
struct ReturnInboxAgentReference;

impl Step for ReturnInboxAgentReference {
    type Input = MutationResult<Option<InboxAgentReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdateInboxAgentFlow {
    action: MutationStep<UpdateInboxAgentInput, UpdateInboxAgentOperation>,
    complete: ReturnInboxAgentReference,
}

impl UpdateInboxAgentFlow {
    fn new(operation: UpdateInboxAgentOperation) -> Result<Self, ValidationError> {
        let complete = ReturnInboxAgentReference;
        let config = MutationStepConfig::new(
            "UpdateInboxAgent",
            StepAnnotations::new(
                "update-inbox-agent",
                "Update inbox agent",
                "Update inbox agent in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &UpdateInboxAgentInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_update_inbox_agent_step(config)?,
            complete,
        })
    }
}

impl Flow for UpdateInboxAgentFlow {
    type StartInput = UpdateInboxAgentInput;

    fn flow_type(&self) -> &'static str {
        "RustResendUpdateInboxAgent"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdateInboxAgentFlow::new(client.update_inbox_agent())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, InboxAgentReference>("updateInboxAgent", |client| {
        UpdateInboxAgentFlow::new(client.update_inbox_agent())
    })
}
