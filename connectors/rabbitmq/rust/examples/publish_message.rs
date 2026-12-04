// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_rabbitmq::{
    Client, PublishMessageInput, PublishMessageOperation, PublishedMessage,
    new_publish_message_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "rabbitmq";

// dex:group group-id:rabbitmq group-label:"RabbitMQ"
// dex:explanation text:"Return the RabbitMQ operation result."
struct ReturnRecord;

impl Step for ReturnRecord {
    type Input = MutationResult<Option<PublishedMessage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct PublishMessageFlow {
    write: MutationStep<PublishMessageInput, PublishMessageOperation>,
    complete: ReturnRecord,
}

impl PublishMessageFlow {
    fn new(operation: PublishMessageOperation) -> Result<Self, ValidationError> {
        let complete = ReturnRecord;
        let config = MutationStepConfig::new(
            "PublishMessage",
            StepAnnotations::new(
                "rabbitmq",
                "RabbitMQ",
                "Publish the message to the specified exchange.",
            ),
            operation,
            ConnectionRef::new("rabbitmq", CONNECTION_NAME),
            |input: &PublishMessageInput| input.clone(),
            BTreeMap::from([("published".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            write: new_publish_message_step(config)?,
            complete,
        })
    }
}

impl Flow for PublishMessageFlow {
    type StartInput = PublishMessageInput;

    fn flow_type(&self) -> &'static str {
        "RustRabbitMQPublishMessage"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.write).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(PublishMessageFlow::new(client.publish_message())?)
}

#[test]
fn retries_and_returns_publish_message() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RabbitMQApi::start("publishMessage-published")?;
    let client = provider.client()?;
    let result: PublishedMessage = support::read_once(
        || PublishMessageFlow::new(client.publish_message()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
