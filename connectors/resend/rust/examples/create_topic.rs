// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, CreateTopicInput, CreateTopicOperation, TopicReference, new_create_topic_step,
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

// dex:group group-id:create-topic group-label:"Create topic"
// dex:explanation text:"Return the TopicReference result."
struct ReturnTopicReference;

impl Step for ReturnTopicReference {
    type Input = MutationResult<Option<TopicReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CreateTopicFlow {
    action: MutationStep<CreateTopicInput, CreateTopicOperation>,
    complete: ReturnTopicReference,
}

impl CreateTopicFlow {
    fn new(operation: CreateTopicOperation) -> Result<Self, ValidationError> {
        let complete = ReturnTopicReference;
        let config = MutationStepConfig::new(
            "CreateTopic",
            StepAnnotations::new("create-topic", "Create topic", "Create topic in Resend."),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &CreateTopicInput| input.clone(),
            BTreeMap::from([("created".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_create_topic_step(config)?,
            complete,
        })
    }
}

impl Flow for CreateTopicFlow {
    type StartInput = CreateTopicInput;

    fn flow_type(&self) -> &'static str {
        "RustResendCreateTopic"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreateTopicFlow::new(client.create_topic())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, TopicReference>("createTopic", |client| {
        CreateTopicFlow::new(client.create_topic())
    })
}
