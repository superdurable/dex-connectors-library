// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_hootsuite::{
    Client, GetMessageInput, GetMessageOperation, OutboundMessage, new_get_message_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "hootsuite";

#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct GetMessageRequest {
    id: String,
}

// dex:group group-id:hootsuite group-label:"Hootsuite"
// dex:explanation text:"Complete the Flow with the selected Hootsuite result."
struct CompleteGetMessage;

impl Step for CompleteGetMessage {
    type Input = QueryResult<Option<OutboundMessage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:hootsuite group-label:"Hootsuite"
// dex:explanation text:"Read the selected Hootsuite message."
struct PrepareGetMessage {
    query: Arc<QueryStep<GetMessageInput, GetMessageOperation>>,
}
impl Step for PrepareGetMessage {
    type Input = GetMessageRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<GetMessageInput, GetMessageOperation>,
        >(&self.query, GetMessageInput { id: input.id }))
    }
}

struct GetMessageFlow {
    start: PrepareGetMessage,
    query: Arc<QueryStep<GetMessageInput, GetMessageOperation>>,
    complete: CompleteGetMessage,
}

impl GetMessageFlow {
    fn new(operation: GetMessageOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetMessage;
        let config = QueryStepConfig::new(
            "GetMessage",
            StepAnnotations::new(
                "hootsuite",
                "GetMessage",
                "Read the selected Hootsuite message.",
            ),
            operation,
            ConnectionRef::new("hootsuite", CONNECTION_NAME),
            |input: &GetMessageInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_message_step(config)?);
        Ok(Self {
            start: PrepareGetMessage {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetMessageFlow {
    type StartInput = GetMessageRequest;

    fn flow_type(&self) -> &'static str {
        "RustHootsuiteGetMessage"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetMessageInput, GetMessageOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetMessageFlow::new(client.get_message())?)
}

#[test]
fn retries_and_returns_get_message() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("getMessage")?;
    let client = provider.client()?;
    let result: OutboundMessage = support::read_once(
        || GetMessageFlow::new(client.get_message()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
