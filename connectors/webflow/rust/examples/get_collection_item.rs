// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_webflow::{
    Client, GetCollectionItemInput, GetCollectionItemOperation, GetCollectionItemOutput,
    new_get_collection_item_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "webflow";

/// Start form for the Webflow getCollectionItem Flow.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
struct GetCollectionItemRequest {
    /// 24-character hexadecimal CMS collection ID.
    #[serde(rename = "collectionId", default)]
    collection_id: String,
    /// 24-character hexadecimal CMS item ID.
    #[serde(rename = "itemId", default)]
    item_id: String,
}

// dex:group group-id:get-collection-item group-label:"GetCollectionItem"
// dex:explanation text:"Complete the Flow with the selected Webflow result."
struct CompleteGetCollectionItem;

impl Step for CompleteGetCollectionItem {
    type Input = QueryResult<Option<GetCollectionItemOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:webflow group-label:"Webflow"
// dex:explanation text:"Map the caller's selection to the Webflow query."
struct PrepareGetCollectionItem {
    query: Arc<QueryStep<GetCollectionItemInput, GetCollectionItemOperation>>,
}
impl Step for PrepareGetCollectionItem {
    type Input = GetCollectionItemRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<GetCollectionItemInput, GetCollectionItemOperation>,
        >(
            &self.query,
            GetCollectionItemInput {
                collection_id: request.collection_id,
                item_id: request.item_id,
            },
        ))
    }
}

struct GetCollectionItemFlow {
    start: PrepareGetCollectionItem,
    query: Arc<QueryStep<GetCollectionItemInput, GetCollectionItemOperation>>,
    complete: CompleteGetCollectionItem,
}

impl GetCollectionItemFlow {
    fn new(operation: GetCollectionItemOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetCollectionItem;
        let config = QueryStepConfig::new(
            "GetCollectionItem",
            StepAnnotations::new(
                "get-collection-item",
                "GetCollectionItem",
                "Read a staged CMS item.",
            ),
            operation,
            ConnectionRef::new("webflow", CONNECTION_NAME),
            |input: &GetCollectionItemInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_collection_item_step(config)?);
        Ok(Self {
            start: PrepareGetCollectionItem {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetCollectionItemFlow {
    type StartInput = GetCollectionItemRequest;

    fn flow_type(&self) -> &'static str {
        "RustWebflowGetCollectionItem"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetCollectionItemInput, GetCollectionItemOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetCollectionItemFlow::new(client.get_collection_item())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getCollectionItem")?;
    let client = fixture.client()?;
    let result: GetCollectionItemOutput = support::read_once(
        || GetCollectionItemFlow::new(client.get_collection_item()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
