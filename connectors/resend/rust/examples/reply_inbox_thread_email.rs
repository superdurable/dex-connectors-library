// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, ReplyInboxThreadEmailInput, ReplyInboxThreadEmailOperation, SentInboxThreadEmail,
    new_reply_inbox_thread_email_step,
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

// dex:group group-id:reply-inbox-thread-email group-label:"Reply inbox thread email"
// dex:explanation text:"Return the SentInboxThreadEmail result."
struct ReturnSentInboxThreadEmail;

impl Step for ReturnSentInboxThreadEmail {
    type Input = MutationResult<Option<SentInboxThreadEmail>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ReplyInboxThreadEmailFlow {
    action: MutationStep<ReplyInboxThreadEmailInput, ReplyInboxThreadEmailOperation>,
    complete: ReturnSentInboxThreadEmail,
}

impl ReplyInboxThreadEmailFlow {
    fn new(operation: ReplyInboxThreadEmailOperation) -> Result<Self, ValidationError> {
        let complete = ReturnSentInboxThreadEmail;
        let config = MutationStepConfig::new(
            "ReplyInboxThreadEmail",
            StepAnnotations::new(
                "reply-inbox-thread-email",
                "Reply inbox thread email",
                "Reply inbox thread email in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ReplyInboxThreadEmailInput| input.clone(),
            BTreeMap::from([("sent".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_reply_inbox_thread_email_step(config)?,
            complete,
        })
    }
}

impl Flow for ReplyInboxThreadEmailFlow {
    type StartInput = ReplyInboxThreadEmailInput;

    fn flow_type(&self) -> &'static str {
        "RustResendReplyInboxThreadEmail"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ReplyInboxThreadEmailFlow::new(
        client.reply_inbox_thread_email(),
    )?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, SentInboxThreadEmail>("replyInboxThreadEmail", |client| {
        ReplyInboxThreadEmailFlow::new(client.reply_inbox_thread_email())
    })
}
