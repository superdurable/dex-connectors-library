// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_tencent_wecom::{
    Client, SendGroupRobotMessageInput, SendGroupRobotMessageOperation, SentGroupRobotMessage,
    new_send_group_robot_message_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "wecom-robot";

// dex:group group-id:wecom group-label:"WeCom"
// dex:explanation text:"Return the WeCom operation result."
struct ReturnRecord;

impl Step for ReturnRecord {
    type Input = MutationResult<Option<SentGroupRobotMessage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct SendGroupRobotMessageFlow {
    write: MutationStep<SendGroupRobotMessageInput, SendGroupRobotMessageOperation>,
    complete: ReturnRecord,
}

impl SendGroupRobotMessageFlow {
    fn new(operation: SendGroupRobotMessageOperation) -> Result<Self, ValidationError> {
        let complete = ReturnRecord;
        let config = MutationStepConfig::new(
            "SendGroupRobotMessage",
            StepAnnotations::new(
                "wecom",
                "WeCom",
                "Post the message to the connected WeCom group robot.",
            ),
            operation,
            ConnectionRef::new("wecom", CONNECTION_NAME),
            |input: &SendGroupRobotMessageInput| input.clone(),
            BTreeMap::from([("sent".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            write: new_send_group_robot_message_step(config)?,
            complete,
        })
    }
}

impl Flow for SendGroupRobotMessageFlow {
    type StartInput = SendGroupRobotMessageInput;

    fn flow_type(&self) -> &'static str {
        "RustWeComSendGroupRobotMessage"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.write).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SendGroupRobotMessageFlow::new(
        client.send_group_robot_message(),
    )?)
}

#[test]
fn retries_and_returns_send_group_robot_message() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::WeComApi::start("sendGroupRobotMessage-sent-text")?;
    let client = provider.client()?;
    let result: SentGroupRobotMessage = support::read_once(
        || SendGroupRobotMessageFlow::new(client.send_group_robot_message()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
