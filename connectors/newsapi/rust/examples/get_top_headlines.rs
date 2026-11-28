// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_newsapi::{
    ArticlePage, Client, GetTopHeadlinesInput, GetTopHeadlinesOperation, new_get_top_headlines_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "newsapi";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
struct HeadlineRequest {
    country: String,
}

// dex:group group-id:get-top-headlines group-label:"GetTopHeadlines"
// dex:explanation text:"Complete the Flow with the selected NewsAPI result."
struct CompleteGetTopHeadlines;

impl Step for CompleteGetTopHeadlines {
    type Input = QueryResult<Option<ArticlePage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:newsapi group-label:"NewsAPI"
// dex:explanation text:"Map the caller's selection to the NewsAPI query."
struct PrepareGetTopHeadlines {
    query: Arc<QueryStep<GetTopHeadlinesInput, GetTopHeadlinesOperation>>,
}
impl Step for PrepareGetTopHeadlines {
    type Input = HeadlineRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = GetTopHeadlinesInput {
            country: request.country,
            ..Default::default()
        };
        Ok(StepDecision::go_to::<
            QueryStep<GetTopHeadlinesInput, GetTopHeadlinesOperation>,
        >(&self.query, filters))
    }
}

struct GetTopHeadlinesFlow {
    start: PrepareGetTopHeadlines,
    query: Arc<QueryStep<GetTopHeadlinesInput, GetTopHeadlinesOperation>>,
    complete: CompleteGetTopHeadlines,
}

impl GetTopHeadlinesFlow {
    fn new(operation: GetTopHeadlinesOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetTopHeadlines;
        let config = QueryStepConfig::new(
            "GetTopHeadlines",
            StepAnnotations::new(
                "get-top-headlines",
                "GetTopHeadlines",
                "Fetch current headlines for a country.",
            ),
            operation,
            ConnectionRef::new("newsapi", CONNECTION_NAME),
            |input: &GetTopHeadlinesInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_top_headlines_step(config)?);
        Ok(Self {
            start: PrepareGetTopHeadlines {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetTopHeadlinesFlow {
    type StartInput = HeadlineRequest;

    fn flow_type(&self) -> &'static str {
        "RustNewsAPIGetTopHeadlines"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetTopHeadlinesInput, GetTopHeadlinesOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetTopHeadlinesFlow::new(client.get_top_headlines())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::NewsApi::start("GetTopHeadlines")?;
    let client = fixture.client()?;
    let result: ArticlePage = support::read_once(
        || GetTopHeadlinesFlow::new(client.get_top_headlines()),
        HeadlineRequest {
            country: "us".into(),
        },
    )?;
    assert_eq!(result.articles[0].published_at, "2026-11-01T00:00:00Z");
    assert!(result.has_more);
    fixture.verify();
    Ok(())
}
