// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, SendEmailInput, SendEmailOperation, SentEmail, new_send_email_step,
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

// dex:group group-id:send-email group-label:"Send one email"
// dex:explanation text:"Return the SentEmail result."
struct ReturnSentEmail;

impl Step for ReturnSentEmail {
    type Input = MutationResult<Option<SentEmail>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct SendEmailFlow {
    action: MutationStep<SendEmailInput, SendEmailOperation>,
    complete: ReturnSentEmail,
}

impl SendEmailFlow {
    fn new(operation: SendEmailOperation) -> Result<Self, ValidationError> {
        let complete = ReturnSentEmail;
        let config = MutationStepConfig::new(
            "SendEmail",
            StepAnnotations::new(
                "send-email",
                "Send one email",
                "Send one email through Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &SendEmailInput| input.clone(),
            BTreeMap::from([("sent".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_send_email_step(config)?,
            complete,
        })
    }
}

impl Flow for SendEmailFlow {
    type StartInput = SendEmailInput;

    fn flow_type(&self) -> &'static str {
        "RustResendSendEmail"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SendEmailFlow::new(client.send_email())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, SentEmail>("sendEmail", |client| {
        SendEmailFlow::new(client.send_email())
    })
}
