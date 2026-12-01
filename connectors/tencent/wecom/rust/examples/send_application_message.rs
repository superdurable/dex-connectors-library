// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_tencent_wecom::{
    Client, SendApplicationMessageInput, SendApplicationMessageOperation, SentApplicationMessage,
    new_send_application_message_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "wecom-app";

// dex:group group-id:wecom group-label:"WeCom"
// dex:explanation text:"Return the WeCom operation result."
struct ReturnRecord;

impl Step for ReturnRecord {
    type Input = MutationResult<Option<SentApplicationMessage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct SendApplicationMessageFlow {
    write: MutationStep<SendApplicationMessageInput, SendApplicationMessageOperation>,
    complete: ReturnRecord,
}

impl SendApplicationMessageFlow {
    fn new(operation: SendApplicationMessageOperation) -> Result<Self, ValidationError> {
        let complete = ReturnRecord;
        let config = MutationStepConfig::new(
            "SendApplicationMessage",
            StepAnnotations::new(
                "wecom",
                "WeCom",
                "Post the message from the connected WeCom application.",
            ),
            operation,
            ConnectionRef::new("wecom", CONNECTION_NAME),
            |input: &SendApplicationMessageInput| input.clone(),
            BTreeMap::from([("sent".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            write: new_send_application_message_step(config)?,
            complete,
        })
    }
}

impl Flow for SendApplicationMessageFlow {
    type StartInput = SendApplicationMessageInput;

    fn flow_type(&self) -> &'static str {
        "RustWeComSendApplicationMessage"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.write).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SendApplicationMessageFlow::new(
        client.send_application_message(),
    )?)
}

#[test]
fn retries_and_returns_send_application_message() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::WeComApi::start("sendApplicationMessage-sent-text")?;
    let client = provider.client()?;
    let result: SentApplicationMessage = support::read_once(
        || SendApplicationMessageFlow::new(client.send_application_message()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
