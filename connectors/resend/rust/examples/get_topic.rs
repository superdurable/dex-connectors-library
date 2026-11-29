// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{Client, GetTopicInput, GetTopicOperation, Topic, new_get_topic_step};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "resend";

// dex:group group-id:get-topic group-label:"Read topic"
// dex:explanation text:"Return the Topic result."
struct ReturnTopic;

impl Step for ReturnTopic {
    type Input = QueryResult<Option<Topic>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetTopicFlow {
    query: QueryStep<GetTopicInput, GetTopicOperation>,
    complete: ReturnTopic,
}

impl GetTopicFlow {
    fn new(operation: GetTopicOperation) -> Result<Self, ValidationError> {
        let complete = ReturnTopic;
        let config = QueryStepConfig::new(
            "GetTopic",
            StepAnnotations::new("get-topic", "Read topic", "Read one topic from Resend."),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &GetTopicInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_topic_step(config)?,
            complete,
        })
    }
}

impl Flow for GetTopicFlow {
    type StartInput = GetTopicInput;

    fn flow_type(&self) -> &'static str {
        "RustResendGetTopic"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetTopicFlow::new(client.get_topic())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, Topic>("getTopic", |client| {
        GetTopicFlow::new(client.get_topic())
    })
}
