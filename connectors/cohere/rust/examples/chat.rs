// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_cohere::{ChatInput, ChatOperation, ChatOutput, Client, new_chat_step};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "cohere";

// dex:group group-id:cohere group-label:"Cohere"
// dex:explanation text:"Return the chat result."
struct ReturnChatOutput;

impl Step for ReturnChatOutput {
    type Input = QueryResult<Option<ChatOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ChatFlow {
    query: QueryStep<ChatInput, ChatOperation>,
    complete: ReturnChatOutput,
}

impl ChatFlow {
    fn new(operation: ChatOperation) -> Result<Self, ValidationError> {
        let complete = ReturnChatOutput;
        let config = QueryStepConfig::new(
            "Chat",
            StepAnnotations::new(
                "cohere",
                "Cohere",
                "Generate a text reply to the conversation.",
            ),
            operation,
            ConnectionRef::new("cohere", CONNECTION_NAME),
            |input: &ChatInput| input.clone(),
            BTreeMap::from([("answered".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_chat_step(config)?,
            complete,
        })
    }
}

impl Flow for ChatFlow {
    type StartInput = ChatInput;

    fn flow_type(&self) -> &'static str {
        "RustCohereChat"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ChatFlow::new(client.chat())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("chat")?;
    let client = fixture.client()?;
    let result: ChatOutput = support::read_once(
        || ChatFlow::new(client.chat()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
