// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, TopicReference, UpdateTopicInput, UpdateTopicOperation, new_update_topic_step,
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

// dex:group group-id:update-topic group-label:"Update topic"
// dex:explanation text:"Return the TopicReference result."
struct ReturnTopicReference;

impl Step for ReturnTopicReference {
    type Input = MutationResult<Option<TopicReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdateTopicFlow {
    action: MutationStep<UpdateTopicInput, UpdateTopicOperation>,
    complete: ReturnTopicReference,
}

impl UpdateTopicFlow {
    fn new(operation: UpdateTopicOperation) -> Result<Self, ValidationError> {
        let complete = ReturnTopicReference;
        let config = MutationStepConfig::new(
            "UpdateTopic",
            StepAnnotations::new("update-topic", "Update topic", "Update topic in Resend."),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &UpdateTopicInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_update_topic_step(config)?,
            complete,
        })
    }
}

impl Flow for UpdateTopicFlow {
    type StartInput = UpdateTopicInput;

    fn flow_type(&self) -> &'static str {
        "RustResendUpdateTopic"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdateTopicFlow::new(client.update_topic())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, TopicReference>("updateTopic", |client| {
        UpdateTopicFlow::new(client.update_topic())
    })
}
