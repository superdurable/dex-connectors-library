// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, DeleteTopicInput, DeleteTopicOperation, DeletedTopic, new_delete_topic_step,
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

// dex:group group-id:delete-topic group-label:"Delete topic"
// dex:explanation text:"Return the DeletedTopic result."
struct ReturnDeletedTopic;

impl Step for ReturnDeletedTopic {
    type Input = MutationResult<Option<DeletedTopic>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct DeleteTopicFlow {
    deletion: MutationStep<DeleteTopicInput, DeleteTopicOperation>,
    complete: ReturnDeletedTopic,
}

impl DeleteTopicFlow {
    fn new(operation: DeleteTopicOperation) -> Result<Self, ValidationError> {
        let complete = ReturnDeletedTopic;
        let config = MutationStepConfig::new(
            "DeleteTopic",
            StepAnnotations::new("delete-topic", "Delete topic", "Delete topic from Resend."),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &DeleteTopicInput| input.clone(),
            BTreeMap::from([("deleted".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            deletion: new_delete_topic_step(config)?,
            complete,
        })
    }
}

impl Flow for DeleteTopicFlow {
    type StartInput = DeleteTopicInput;

    fn flow_type(&self) -> &'static str {
        "RustResendDeleteTopic"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.deletion).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DeleteTopicFlow::new(client.delete_topic())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, DeletedTopic>("deleteTopic", |client| {
        DeleteTopicFlow::new(client.delete_topic())
    })
}
