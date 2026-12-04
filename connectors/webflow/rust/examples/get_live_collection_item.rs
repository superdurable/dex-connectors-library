// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_webflow::{
    Client, GetCollectionItemInput, GetCollectionItemOutput, GetLiveCollectionItemOperation,
    new_get_live_collection_item_step,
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

/// Start form for the Webflow getLiveCollectionItem Flow.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
struct GetLiveCollectionItemRequest {
    /// 24-character hexadecimal CMS collection ID.
    #[serde(rename = "collectionId", default)]
    collection_id: String,
    /// 24-character hexadecimal CMS item ID.
    #[serde(rename = "itemId", default)]
    item_id: String,
}

// dex:group group-id:get-live-collection-item group-label:"GetLiveCollectionItem"
// dex:explanation text:"Complete the Flow with the selected Webflow result."
struct CompleteGetLiveCollectionItem;

impl Step for CompleteGetLiveCollectionItem {
    type Input = QueryResult<Option<GetCollectionItemOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:webflow group-label:"Webflow"
// dex:explanation text:"Map the caller's selection to the Webflow query."
struct PrepareGetLiveCollectionItem {
    query: Arc<QueryStep<GetCollectionItemInput, GetLiveCollectionItemOperation>>,
}
impl Step for PrepareGetLiveCollectionItem {
    type Input = GetLiveCollectionItemRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<GetCollectionItemInput, GetLiveCollectionItemOperation>,
        >(
            &self.query,
            GetCollectionItemInput {
                collection_id: request.collection_id,
                item_id: request.item_id,
            },
        ))
    }
}

struct GetLiveCollectionItemFlow {
    start: PrepareGetLiveCollectionItem,
    query: Arc<QueryStep<GetCollectionItemInput, GetLiveCollectionItemOperation>>,
    complete: CompleteGetLiveCollectionItem,
}

impl GetLiveCollectionItemFlow {
    fn new(operation: GetLiveCollectionItemOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetLiveCollectionItem;
        let config = QueryStepConfig::new(
            "GetLiveCollectionItem",
            StepAnnotations::new(
                "get-live-collection-item",
                "GetLiveCollectionItem",
                "Read a published CMS item.",
            ),
            operation,
            ConnectionRef::new("webflow", CONNECTION_NAME),
            |input: &GetCollectionItemInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_live_collection_item_step(config)?);
        Ok(Self {
            start: PrepareGetLiveCollectionItem {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetLiveCollectionItemFlow {
    type StartInput = GetLiveCollectionItemRequest;

    fn flow_type(&self) -> &'static str {
        "RustWebflowGetLiveCollectionItem"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetCollectionItemInput, GetLiveCollectionItemOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetLiveCollectionItemFlow::new(
        client.get_live_collection_item(),
    )?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getLiveCollectionItem")?;
    let client = fixture.client()?;
    let result: GetCollectionItemOutput = support::read_once(
        || GetLiveCollectionItemFlow::new(client.get_live_collection_item()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
