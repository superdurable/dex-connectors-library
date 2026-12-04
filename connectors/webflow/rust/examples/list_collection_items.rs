// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_webflow::{
    Client, ListCollectionItemsInput, ListCollectionItemsOperation, ListCollectionItemsOutput,
    new_list_collection_items_step,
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

/// Start form for the Webflow listCollectionItems Flow.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
struct ListCollectionItemsRequest {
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

// dex:group group-id:list-collection-items group-label:"ListCollectionItems"
// dex:explanation text:"Complete the Flow with the selected Webflow result."
struct CompleteListCollectionItems;

impl Step for CompleteListCollectionItems {
    type Input = QueryResult<Option<ListCollectionItemsOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:webflow group-label:"Webflow"
// dex:explanation text:"Map the caller's selection to the Webflow query."
struct PrepareListCollectionItems {
    query: Arc<QueryStep<ListCollectionItemsInput, ListCollectionItemsOperation>>,
}
impl Step for PrepareListCollectionItems {
    type Input = ListCollectionItemsRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<ListCollectionItemsInput, ListCollectionItemsOperation>,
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

struct ListCollectionItemsFlow {
    start: PrepareListCollectionItems,
    query: Arc<QueryStep<ListCollectionItemsInput, ListCollectionItemsOperation>>,
    complete: CompleteListCollectionItems,
}

impl ListCollectionItemsFlow {
    fn new(operation: ListCollectionItemsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListCollectionItems;
        let config = QueryStepConfig::new(
            "ListCollectionItems",
            StepAnnotations::new(
                "list-collection-items",
                "ListCollectionItems",
                "List a page of staged CMS items.",
            ),
            operation,
            ConnectionRef::new("webflow", CONNECTION_NAME),
            |input: &ListCollectionItemsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_collection_items_step(config)?);
        Ok(Self {
            start: PrepareListCollectionItems {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListCollectionItemsFlow {
    type StartInput = ListCollectionItemsRequest;

    fn flow_type(&self) -> &'static str {
        "RustWebflowListCollectionItems"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListCollectionItemsInput, ListCollectionItemsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListCollectionItemsFlow::new(
        client.list_collection_items(),
    )?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("listCollectionItems")?;
    let client = fixture.client()?;
    let result: ListCollectionItemsOutput = support::read_once(
        || ListCollectionItemsFlow::new(client.list_collection_items()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
