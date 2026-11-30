// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_plaid::{Client, GetItemInput, GetItemOperation, ItemSummary, new_get_item_step};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "plaid";

/// Start input for the application bound to the connection.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct GetItemRequest {}

// dex:group group-id:plaid group-label:"Plaid"
// dex:explanation text:"Complete the Flow with the selected Plaid result."
struct CompleteGetItem;

impl Step for CompleteGetItem {
    type Input = QueryResult<Option<ItemSummary>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:plaid group-label:"Plaid"
// dex:explanation text:"Read the identity and products for the linked Item."
struct PrepareGetItem {
    query: Arc<QueryStep<GetItemInput, GetItemOperation>>,
}
impl Step for PrepareGetItem {
    type Input = GetItemRequest;
    fn execute(&self, _: &mut Context, _: Self::Input) -> HandlerResult<StepDecision> {
        let input = GetItemInput {};
        Ok(StepDecision::go_to::<
            QueryStep<GetItemInput, GetItemOperation>,
        >(&self.query, input))
    }
}

struct GetItemFlow {
    start: PrepareGetItem,
    query: Arc<QueryStep<GetItemInput, GetItemOperation>>,
    complete: CompleteGetItem,
}

impl GetItemFlow {
    fn new(operation: GetItemOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetItem;
        let config = QueryStepConfig::new(
            "GetItem",
            StepAnnotations::new(
                "plaid",
                "GetItem",
                "Read the identity and products for the linked Item.",
            ),
            operation,
            ConnectionRef::new("plaid", CONNECTION_NAME),
            |input: &GetItemInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_item_step(config)?);
        Ok(Self {
            start: PrepareGetItem {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetItemFlow {
    type StartInput = GetItemRequest;

    fn flow_type(&self) -> &'static str {
        "RustPlaidGetItem"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetItemInput, GetItemOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetItemFlow::new(client.get_item())?)
}

#[test]
fn retries_and_returns_get_item() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("getItem-found")?;
    let client = provider.client()?;
    let result: ItemSummary = support::read_once(
        || GetItemFlow::new(client.get_item()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
