// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_newsapi::{
    ArticlePage, Client, SearchArticlesInput, SearchArticlesOperation, new_search_articles_step,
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
struct ArticleSearchRequest {
    query: String,
}

// dex:group group-id:search-articles group-label:"SearchArticles"
// dex:explanation text:"Complete the Flow with the selected NewsAPI result."
struct CompleteSearchArticles;

impl Step for CompleteSearchArticles {
    type Input = QueryResult<Option<ArticlePage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:newsapi group-label:"NewsAPI"
// dex:explanation text:"Map the caller's selection to the NewsAPI query."
struct PrepareSearchArticles {
    query: Arc<QueryStep<SearchArticlesInput, SearchArticlesOperation>>,
}
impl Step for PrepareSearchArticles {
    type Input = ArticleSearchRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = SearchArticlesInput {
            query: request.query,
            ..Default::default()
        };
        Ok(StepDecision::go_to::<
            QueryStep<SearchArticlesInput, SearchArticlesOperation>,
        >(&self.query, filters))
    }
}

struct SearchArticlesFlow {
    start: PrepareSearchArticles,
    query: Arc<QueryStep<SearchArticlesInput, SearchArticlesOperation>>,
    complete: CompleteSearchArticles,
}

impl SearchArticlesFlow {
    fn new(operation: SearchArticlesOperation) -> Result<Self, ValidationError> {
        let complete = CompleteSearchArticles;
        let config = QueryStepConfig::new(
            "SearchArticles",
            StepAnnotations::new(
                "search-articles",
                "SearchArticles",
                "Search articles matching a keyword.",
            ),
            operation,
            ConnectionRef::new("newsapi", CONNECTION_NAME),
            |input: &SearchArticlesInput| input.clone(),
            BTreeMap::from([("searched".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_search_articles_step(config)?);
        Ok(Self {
            start: PrepareSearchArticles {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for SearchArticlesFlow {
    type StartInput = ArticleSearchRequest;

    fn flow_type(&self) -> &'static str {
        "RustNewsAPISearchArticles"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<SearchArticlesInput, SearchArticlesOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SearchArticlesFlow::new(client.search_articles())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::NewsApi::start("SearchArticles")?;
    let client = fixture.client()?;
    let result: ArticlePage = support::read_once(
        || SearchArticlesFlow::new(client.search_articles()),
        ArticleSearchRequest {
            query: "space".into(),
        },
    )?;
    assert_eq!(result.articles[0].title, "Morning edition");
    assert_eq!(result.page, 1);
    assert!(!result.has_more);
    fixture.verify();
    Ok(())
}
