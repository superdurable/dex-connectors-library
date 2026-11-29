// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_webflow::{
    Client, GetCollectionInput, GetCollectionOperation, GetCollectionOutput,
    new_get_collection_step,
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

/// Start form for the Webflow getCollection Flow.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
struct GetCollectionRequest {
    /// 24-character hexadecimal CMS collection ID.
    #[serde(rename = "collectionId", default)]
    collection_id: String,
}

// dex:group group-id:get-collection group-label:"GetCollection"
// dex:explanation text:"Complete the Flow with the selected Webflow result."
struct CompleteGetCollection;

impl Step for CompleteGetCollection {
    type Input = QueryResult<Option<GetCollectionOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:webflow group-label:"Webflow"
// dex:explanation text:"Map the caller's selection to the Webflow query."
struct PrepareGetCollection {
    query: Arc<QueryStep<GetCollectionInput, GetCollectionOperation>>,
}
impl Step for PrepareGetCollection {
    type Input = GetCollectionRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<GetCollectionInput, GetCollectionOperation>,
        >(
            &self.query,
            GetCollectionInput {
                collection_id: request.collection_id,
            },
        ))
    }
}

struct GetCollectionFlow {
    start: PrepareGetCollection,
    query: Arc<QueryStep<GetCollectionInput, GetCollectionOperation>>,
    complete: CompleteGetCollection,
}

impl GetCollectionFlow {
    fn new(operation: GetCollectionOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetCollection;
        let config = QueryStepConfig::new(
            "GetCollection",
            StepAnnotations::new(
                "get-collection",
                "GetCollection",
                "Read a CMS collection and its schema.",
            ),
            operation,
            ConnectionRef::new("webflow", CONNECTION_NAME),
            |input: &GetCollectionInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_collection_step(config)?);
        Ok(Self {
            start: PrepareGetCollection {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetCollectionFlow {
    type StartInput = GetCollectionRequest;

    fn flow_type(&self) -> &'static str {
        "RustWebflowGetCollection"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetCollectionInput, GetCollectionOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetCollectionFlow::new(client.get_collection())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getCollection")?;
    let client = fixture.client()?;
    let result: GetCollectionOutput = support::read_once(
        || GetCollectionFlow::new(client.get_collection()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
