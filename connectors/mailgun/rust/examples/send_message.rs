// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_mailgun::{
    Client, SendMessageInput, SendMessageOperation, SentMessage, new_send_message_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "mailgun";

// dex:group group-id:mailgun group-label:"Mailgun"
// dex:explanation text:"Return the Mailgun operation result."
struct ReturnRecord;

impl Step for ReturnRecord {
    type Input = MutationResult<Option<SentMessage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct SendMessageFlow {
    write: MutationStep<SendMessageInput, SendMessageOperation>,
    complete: ReturnRecord,
}

impl SendMessageFlow {
    fn new(operation: SendMessageOperation) -> Result<Self, ValidationError> {
        let complete = ReturnRecord;
        let config = MutationStepConfig::new(
            "SendMessage",
            StepAnnotations::new(
                "mailgun",
                "Mailgun",
                "Queue one message through a verified domain.",
            ),
            operation,
            ConnectionRef::new("mailgun", CONNECTION_NAME),
            |input: &SendMessageInput| input.clone(),
            BTreeMap::from([("sent".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            write: new_send_message_step(config)?,
            complete,
        })
    }
}

impl Flow for SendMessageFlow {
    type StartInput = SendMessageInput;

    fn flow_type(&self) -> &'static str {
        "RustMailgunSendMessage"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.write).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SendMessageFlow::new(client.send_message())?)
}

#[test]
fn retries_and_returns_send_message() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::MailgunApi::start("sendMessage-retryThenSent")?;
    let client = provider.client()?;
    let result: SentMessage = support::read_once(
        || SendMessageFlow::new(client.send_message()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
