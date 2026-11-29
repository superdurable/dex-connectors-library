// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, ForwardInboxThreadEmailInput, ForwardInboxThreadEmailOperation, SentInboxThreadEmail,
    new_forward_inbox_thread_email_step,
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

// dex:group group-id:forward-inbox-thread-email group-label:"Forward inbox thread email"
// dex:explanation text:"Return the SentInboxThreadEmail result."
struct ReturnSentInboxThreadEmail;

impl Step for ReturnSentInboxThreadEmail {
    type Input = MutationResult<Option<SentInboxThreadEmail>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ForwardInboxThreadEmailFlow {
    action: MutationStep<ForwardInboxThreadEmailInput, ForwardInboxThreadEmailOperation>,
    complete: ReturnSentInboxThreadEmail,
}

impl ForwardInboxThreadEmailFlow {
    fn new(operation: ForwardInboxThreadEmailOperation) -> Result<Self, ValidationError> {
        let complete = ReturnSentInboxThreadEmail;
        let config = MutationStepConfig::new(
            "ForwardInboxThreadEmail",
            StepAnnotations::new(
                "forward-inbox-thread-email",
                "Forward inbox thread email",
                "Forward inbox thread email in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ForwardInboxThreadEmailInput| input.clone(),
            BTreeMap::from([("sent".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_forward_inbox_thread_email_step(config)?,
            complete,
        })
    }
}

impl Flow for ForwardInboxThreadEmailFlow {
    type StartInput = ForwardInboxThreadEmailInput;

    fn flow_type(&self) -> &'static str {
        "RustResendForwardInboxThreadEmail"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ForwardInboxThreadEmailFlow::new(
        client.forward_inbox_thread_email(),
    )?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, SentInboxThreadEmail>("forwardInboxThreadEmail", |client| {
        ForwardInboxThreadEmailFlow::new(client.forward_inbox_thread_email())
    })
}
