// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_meta_whatsapp_business::{
    Client, SendTextMessageInput, SendTextMessageOperation, SentMessage, new_send_text_message_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "whatsapp-business";

// dex:group group-id:whatsapp-business group-label:"WhatsApp"
// dex:explanation text:"Return the WhatsApp operation result."
struct ReturnRecord;

impl Step for ReturnRecord {
    type Input = MutationResult<Option<SentMessage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct SendTextMessageFlow {
    write: MutationStep<SendTextMessageInput, SendTextMessageOperation>,
    complete: ReturnRecord,
}

impl SendTextMessageFlow {
    fn new(operation: SendTextMessageOperation) -> Result<Self, ValidationError> {
        let complete = ReturnRecord;
        let config = MutationStepConfig::new(
            "SendTextMessage",
            StepAnnotations::new(
                "whatsapp-business",
                "WhatsApp",
                "Send the text message from the registered WhatsApp phone number.",
            ),
            operation,
            ConnectionRef::new("whatsapp-business", CONNECTION_NAME),
            |input: &SendTextMessageInput| input.clone(),
            BTreeMap::from([("sent".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            write: new_send_text_message_step(config)?,
            complete,
        })
    }
}

impl Flow for SendTextMessageFlow {
    type StartInput = SendTextMessageInput;

    fn flow_type(&self) -> &'static str {
        "RustWhatsAppSendTextMessage"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.write).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SendTextMessageFlow::new(client.send_text_message())?)
}

#[test]
fn retries_and_returns_send_text_message() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::WhatsAppApi::start("sendTextMessage-success")?;
    let client = provider.client()?;
    let result: SentMessage = support::read_once(
        || SendTextMessageFlow::new(client.send_text_message()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
