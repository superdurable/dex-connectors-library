// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_x_twitter::{
    Client, PostPage, SearchRecentPostsInput, SearchRecentPostsOperation,
    new_search_recent_posts_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "x-twitter";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct SearchRecentPostsRequest {
    query: String,
    #[serde(default)]
    next_token: String,
    #[serde(default)]
    max_results: i64,
}

// dex:group group-id:search-recent-posts group-label:"SearchRecentPosts"
// dex:explanation text:"Complete the Flow with the selected X result."
struct CompleteSearchRecentPosts;

impl Step for CompleteSearchRecentPosts {
    type Input = QueryResult<Option<PostPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:x-twitter group-label:"X"
// dex:explanation text:"Map the caller's selection to the X query."
struct PrepareSearchRecentPosts {
    query: Arc<QueryStep<SearchRecentPostsInput, SearchRecentPostsOperation>>,
}
impl Step for PrepareSearchRecentPosts {
    type Input = SearchRecentPostsRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = SearchRecentPostsInput {
            query: request.query,
            next_token: request.next_token,
            max_results: request.max_results,
        };
        Ok(StepDecision::go_to::<
            QueryStep<SearchRecentPostsInput, SearchRecentPostsOperation>,
        >(&self.query, filters))
    }
}

struct SearchRecentPostsFlow {
    start: PrepareSearchRecentPosts,
    query: Arc<QueryStep<SearchRecentPostsInput, SearchRecentPostsOperation>>,
    complete: CompleteSearchRecentPosts,
}

impl SearchRecentPostsFlow {
    fn new(operation: SearchRecentPostsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteSearchRecentPosts;
        let config = QueryStepConfig::new(
            "SearchRecentPosts",
            StepAnnotations::new(
                "search-recent-posts",
                "SearchRecentPosts",
                "Search one page of recent public Posts.",
            ),
            operation,
            ConnectionRef::new("x-twitter", CONNECTION_NAME),
            |input: &SearchRecentPostsInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_search_recent_posts_step(config)?);
        Ok(Self {
            start: PrepareSearchRecentPosts {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for SearchRecentPostsFlow {
    type StartInput = SearchRecentPostsRequest;

    fn flow_type(&self) -> &'static str {
        "RustXSearchRecentPosts"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<SearchRecentPostsInput, SearchRecentPostsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SearchRecentPostsFlow::new(client.search_recent_posts())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("searchRecentPosts")?;
    let client = fixture.client()?;
    let result: PostPage = support::read_once(
        || SearchRecentPostsFlow::new(client.search_recent_posts()),
        SearchRecentPostsRequest {
            query: "from:ada".into(),
            next_token: "ABC123".into(),
            max_results: 10,
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
