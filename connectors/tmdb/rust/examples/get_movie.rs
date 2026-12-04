// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_tmdb::{Client, GetMovieInput, GetMovieOperation, Movie, new_get_movie_step};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "tmdb";

/// Start form for the TMDB getMovie Flow.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
struct GetMovieRequest {
    id: i64,
}

// dex:group group-id:get-movie group-label:"GetMovie"
// dex:explanation text:"Complete the Flow with the selected TMDB result."
struct CompleteGetMovie;

impl Step for CompleteGetMovie {
    type Input = QueryResult<Option<Movie>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:tmdb group-label:"TMDB"
// dex:explanation text:"Map the caller's selection to the TMDB query."
struct PrepareGetMovie {
    query: Arc<QueryStep<GetMovieInput, GetMovieOperation>>,
}
impl Step for PrepareGetMovie {
    type Input = GetMovieRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<GetMovieInput, GetMovieOperation>,
        >(&self.query, GetMovieInput { id: request.id }))
    }
}

struct GetMovieFlow {
    start: PrepareGetMovie,
    query: Arc<QueryStep<GetMovieInput, GetMovieOperation>>,
    complete: CompleteGetMovie,
}

impl GetMovieFlow {
    fn new(operation: GetMovieOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetMovie;
        let config = QueryStepConfig::new(
            "GetMovie",
            StepAnnotations::new("get-movie", "GetMovie", "Read one TMDB movie by ID."),
            operation,
            ConnectionRef::new("tmdb", CONNECTION_NAME),
            |input: &GetMovieInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_movie_step(config)?);
        Ok(Self {
            start: PrepareGetMovie {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetMovieFlow {
    type StartInput = GetMovieRequest;

    fn flow_type(&self) -> &'static str {
        "RustTMDBGetMovie"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetMovieInput, GetMovieOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetMovieFlow::new(client.get_movie())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getMovie")?;
    let client = fixture.client()?;
    let result: Movie = support::read_once(
        || GetMovieFlow::new(client.get_movie()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
