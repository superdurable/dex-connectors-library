// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_webflow::{
    Client, ListCollectionsInput, ListCollectionsOperation, ListCollectionsOutput,
    new_list_collections_step,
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

/// Start form for the Webflow listCollections Flow.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
struct ListCollectionsRequest {
    /// 24-character hexadecimal Webflow site ID.
    #[serde(rename = "siteId", default)]
    site_id: String,
}

// dex:group group-id:list-collections group-label:"ListCollections"
// dex:explanation text:"Complete the Flow with the selected Webflow result."
struct CompleteListCollections;

impl Step for CompleteListCollections {
    type Input = QueryResult<Option<ListCollectionsOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:webflow group-label:"Webflow"
// dex:explanation text:"Map the caller's selection to the Webflow query."
struct PrepareListCollections {
    query: Arc<QueryStep<ListCollectionsInput, ListCollectionsOperation>>,
}
impl Step for PrepareListCollections {
    type Input = ListCollectionsRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<ListCollectionsInput, ListCollectionsOperation>,
        >(
            &self.query,
            ListCollectionsInput {
                site_id: request.site_id,
            },
        ))
    }
}

struct ListCollectionsFlow {
    start: PrepareListCollections,
    query: Arc<QueryStep<ListCollectionsInput, ListCollectionsOperation>>,
    complete: CompleteListCollections,
}

impl ListCollectionsFlow {
    fn new(operation: ListCollectionsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListCollections;
        let config = QueryStepConfig::new(
            "ListCollections",
            StepAnnotations::new(
                "list-collections",
                "ListCollections",
                "List CMS collections in a site.",
            ),
            operation,
            ConnectionRef::new("webflow", CONNECTION_NAME),
            |input: &ListCollectionsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_collections_step(config)?);
        Ok(Self {
            start: PrepareListCollections {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListCollectionsFlow {
    type StartInput = ListCollectionsRequest;

    fn flow_type(&self) -> &'static str {
        "RustWebflowListCollections"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListCollectionsInput, ListCollectionsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListCollectionsFlow::new(client.list_collections())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("listCollections")?;
    let client = fixture.client()?;
    let result: ListCollectionsOutput = support::read_once(
        || ListCollectionsFlow::new(client.list_collections()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
