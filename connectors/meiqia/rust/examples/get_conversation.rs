// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_meiqia::{
    Client, GetConversationInput, GetConversationOperation, GetConversationOutput,
    new_get_conversation_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "meiqia";

// dex:group group-id:conversations group-label:"Conversations"
// dex:explanation text:"Return the conversation metadata."
struct ReturnConversation;

impl Step for ReturnConversation {
    type Input = QueryResult<Option<GetConversationOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetConversationFlow {
    query: QueryStep<GetConversationInput, GetConversationOperation>,
    complete: ReturnConversation,
}

impl GetConversationFlow {
    fn new(operation: GetConversationOperation) -> Result<Self, ValidationError> {
        let complete = ReturnConversation;
        let config = QueryStepConfig::new(
            "GetConversation",
            StepAnnotations::new(
                "conversations",
                "Conversations",
                "Read the conversation metadata.",
            ),
            operation,
            ConnectionRef::new("meiqia", CONNECTION_NAME),
            |input: &GetConversationInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_conversation_step(config)?,
            complete,
        })
    }
}

impl Flow for GetConversationFlow {
    type StartInput = GetConversationInput;

    fn flow_type(&self) -> &'static str {
        "RustMeiqiaGetConversation"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetConversationFlow::new(client.get_conversation())?)
}

#[test]
fn retries_and_returns_only_metadata() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new());
    let client = provider.client()?;
    let result: GetConversationOutput = support::read_once(
        || GetConversationFlow::new(client.get_conversation()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
