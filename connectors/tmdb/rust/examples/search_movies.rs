// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_tmdb::{
    Client, MoviePage, SearchMoviesInput, SearchMoviesOperation, new_search_movies_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "tmdb";

/// Start form for the TMDB searchMovies Flow.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
struct SearchMoviesRequest {
    query: String,
    #[serde(default)]
    page: i64,
}

// dex:group group-id:search-movies group-label:"SearchMovies"
// dex:explanation text:"Complete the Flow with the selected TMDB result."
struct CompleteSearchMovies;

impl Step for CompleteSearchMovies {
    type Input = QueryResult<Option<MoviePage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:tmdb group-label:"TMDB"
// dex:explanation text:"Map the caller's selection to the TMDB query."
struct PrepareSearchMovies {
    query: Arc<QueryStep<SearchMoviesInput, SearchMoviesOperation>>,
}
impl Step for PrepareSearchMovies {
    type Input = SearchMoviesRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<SearchMoviesInput, SearchMoviesOperation>,
        >(
            &self.query,
            SearchMoviesInput {
                query: request.query,
                page: request.page,
            },
        ))
    }
}

struct SearchMoviesFlow {
    start: PrepareSearchMovies,
    query: Arc<QueryStep<SearchMoviesInput, SearchMoviesOperation>>,
    complete: CompleteSearchMovies,
}

impl SearchMoviesFlow {
    fn new(operation: SearchMoviesOperation) -> Result<Self, ValidationError> {
        let complete = CompleteSearchMovies;
        let config = QueryStepConfig::new(
            "SearchMovies",
            StepAnnotations::new("search-movies", "SearchMovies", "Search TMDB for movies."),
            operation,
            ConnectionRef::new("tmdb", CONNECTION_NAME),
            |input: &SearchMoviesInput| input.clone(),
            BTreeMap::from([("searched".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_search_movies_step(config)?);
        Ok(Self {
            start: PrepareSearchMovies {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for SearchMoviesFlow {
    type StartInput = SearchMoviesRequest;

    fn flow_type(&self) -> &'static str {
        "RustTMDBSearchMovies"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<SearchMoviesInput, SearchMoviesOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SearchMoviesFlow::new(client.search_movies())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("searchMovies")?;
    let client = fixture.client()?;
    let result: MoviePage = support::read_once(
        || SearchMoviesFlow::new(client.search_movies()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
