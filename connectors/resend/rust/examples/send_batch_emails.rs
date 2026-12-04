// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, SendBatchEmailsInput, SendBatchEmailsOperation, SentEmailPage,
    new_send_batch_emails_step,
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

// dex:group group-id:send-batch-emails group-label:"Send an ordered batch of emails"
// dex:explanation text:"Return the SentEmailPage result."
struct ReturnSentEmailPage;

impl Step for ReturnSentEmailPage {
    type Input = MutationResult<Option<SentEmailPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct SendBatchEmailsFlow {
    action: MutationStep<SendBatchEmailsInput, SendBatchEmailsOperation>,
    complete: ReturnSentEmailPage,
}

impl SendBatchEmailsFlow {
    fn new(operation: SendBatchEmailsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnSentEmailPage;
        let config = MutationStepConfig::new(
            "SendBatchEmails",
            StepAnnotations::new(
                "send-batch-emails",
                "Send an ordered batch of emails",
                "Send an ordered batch of emails through Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &SendBatchEmailsInput| input.clone(),
            BTreeMap::from([("sent".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_send_batch_emails_step(config)?,
            complete,
        })
    }
}

impl Flow for SendBatchEmailsFlow {
    type StartInput = SendBatchEmailsInput;

    fn flow_type(&self) -> &'static str {
        "RustResendSendBatchEmails"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SendBatchEmailsFlow::new(client.send_batch_emails())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, SentEmailPage>("sendBatchEmails", |client| {
        SendBatchEmailsFlow::new(client.send_batch_emails())
    })
}
