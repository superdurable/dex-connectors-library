// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_basecamp::{
    ListMessagesInput, ListMessagesOperation, MessagesPage, ResourceQueries, new_list_messages_step,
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
struct ReturnMessagesPage;

impl Step for ReturnMessagesPage {
    type Input = QueryResult<Option<MessagesPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListMessagesFlow {
    query: QueryStep<ListMessagesInput, ListMessagesOperation>,
    complete: ReturnMessagesPage,
}

impl ListMessagesFlow {
    fn new(operation: ListMessagesOperation) -> Result<Self, ValidationError> {
        let complete = ReturnMessagesPage;
        let config = QueryStepConfig::new(
            "ListMessages",
            StepAnnotations::new(
                "basecamp-resources",
                "Basecamp resources",
                "List messages on the selected message board.",
            ),
            operation,
            ConnectionRef::new("basecamp", CONNECTION_NAME),
            |input: &ListMessagesInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_messages_step(config)?,
            complete,
        })
    }
}

impl Flow for ListMessagesFlow {
    type StartInput = ListMessagesInput;

    fn flow_type(&self) -> &'static str {
        "RustBasecampListMessages"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let queries = ResourceQueries::from_project(&project, CONNECTION_NAME)?;
    support::serve(ListMessagesFlow::new(queries.list_messages())?)
}

#[test]
fn read_resource_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("listMessages-success")?;
    let queries = provider.client()?;
    let result: MessagesPage = support::read_once(
        || ListMessagesFlow::new(queries.list_messages()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
