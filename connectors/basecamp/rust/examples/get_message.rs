// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_basecamp::{
    GetMessageInput, GetMessageOperation, Message, ResourceQueries, new_get_message_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::{collections::BTreeMap, error::Error};

const CONNECTION_NAME: &str = "basecamp";

// dex:group group-id:basecamp-resources group-label:"Basecamp resources"
// dex:explanation text:"Return the selected Basecamp resources to the caller."
struct ReturnMessage;

impl Step for ReturnMessage {
    type Input = QueryResult<Option<Message>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetMessageFlow {
    query: QueryStep<GetMessageInput, GetMessageOperation>,
    complete: ReturnMessage,
}

impl GetMessageFlow {
    fn new(operation: GetMessageOperation) -> Result<Self, ValidationError> {
        let complete = ReturnMessage;
        let config = QueryStepConfig::new(
            "GetMessage",
            StepAnnotations::new(
                "basecamp-resources",
                "Basecamp resources",
                "Read the selected message.",
            ),
            operation,
            ConnectionRef::new("basecamp", CONNECTION_NAME),
            |input: &GetMessageInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_message_step(config)?,
            complete,
        })
    }
}

impl Flow for GetMessageFlow {
    type StartInput = GetMessageInput;

    fn flow_type(&self) -> &'static str {
        "RustBasecampGetMessage"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let queries = ResourceQueries::from_project(&project, CONNECTION_NAME)?;
    support::serve(GetMessageFlow::new(queries.get_message())?)
}

#[test]
fn read_resource_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("getMessage-success")?;
    let queries = provider.client()?;
    let result: Message = support::read_once(
        || GetMessageFlow::new(queries.get_message()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
