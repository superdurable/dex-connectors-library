// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_webflow::{
    Client, ListCollectionItemsInput, ListCollectionItemsOutput, ListLiveCollectionItemsOperation,
    new_list_live_collection_items_step,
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

/// Start form for the Webflow listLiveCollectionItems Flow.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
struct ListLiveCollectionItemsRequest {
    /// 24-character hexadecimal CMS collection ID.
    #[serde(rename = "collectionId", default)]
    collection_id: String,
    /// Page size up to 100. Zero uses the provider default.
    #[serde(rename = "limit", default)]
    limit: i64,
    /// Zero-based page offset.
    #[serde(rename = "offset", default)]
    offset: i64,
}

// dex:group group-id:list-live-collection-items group-label:"ListLiveCollectionItems"
// dex:explanation text:"Complete the Flow with the selected Webflow result."
struct CompleteListLiveCollectionItems;

impl Step for CompleteListLiveCollectionItems {
    type Input = QueryResult<Option<ListCollectionItemsOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:webflow group-label:"Webflow"
// dex:explanation text:"Map the caller's selection to the Webflow query."
struct PrepareListLiveCollectionItems {
    query: Arc<QueryStep<ListCollectionItemsInput, ListLiveCollectionItemsOperation>>,
}
impl Step for PrepareListLiveCollectionItems {
    type Input = ListLiveCollectionItemsRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<ListCollectionItemsInput, ListLiveCollectionItemsOperation>,
        >(
            &self.query,
            ListCollectionItemsInput {
                collection_id: request.collection_id,
                limit: request.limit,
                offset: request.offset,
            },
        ))
    }
}

struct ListLiveCollectionItemsFlow {
    start: PrepareListLiveCollectionItems,
    query: Arc<QueryStep<ListCollectionItemsInput, ListLiveCollectionItemsOperation>>,
    complete: CompleteListLiveCollectionItems,
}

impl ListLiveCollectionItemsFlow {
    fn new(operation: ListLiveCollectionItemsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListLiveCollectionItems;
        let config = QueryStepConfig::new(
            "ListLiveCollectionItems",
            StepAnnotations::new(
                "list-live-collection-items",
                "ListLiveCollectionItems",
                "List a page of published CMS items.",
            ),
            operation,
            ConnectionRef::new("webflow", CONNECTION_NAME),
            |input: &ListCollectionItemsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_live_collection_items_step(config)?);
        Ok(Self {
            start: PrepareListLiveCollectionItems {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListLiveCollectionItemsFlow {
    type StartInput = ListLiveCollectionItemsRequest;

    fn flow_type(&self) -> &'static str {
        "RustWebflowListLiveCollectionItems"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListCollectionItemsInput, ListLiveCollectionItemsOperation>>(
                &self.query,
            )
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListLiveCollectionItemsFlow::new(
        client.list_live_collection_items(),
    )?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("listLiveCollectionItems")?;
    let client = fixture.client()?;
    let result: ListCollectionItemsOutput = support::read_once(
        || ListLiveCollectionItemsFlow::new(client.list_live_collection_items()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
