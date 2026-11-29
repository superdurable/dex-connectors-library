// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_tmdb::{Client, SearchTVInput, SearchTVOperation, TVPage, new_search_tv_step};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "tmdb";

/// Start form for the TMDB searchTV Flow.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
struct SearchTVRequest {
    query: String,
    #[serde(default)]
    page: i64,
}

// dex:group group-id:search-tv group-label:"SearchTV"
// dex:explanation text:"Complete the Flow with the selected TMDB result."
struct CompleteSearchTV;

impl Step for CompleteSearchTV {
    type Input = QueryResult<Option<TVPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:tmdb group-label:"TMDB"
// dex:explanation text:"Map the caller's selection to the TMDB query."
struct PrepareSearchTV {
    query: Arc<QueryStep<SearchTVInput, SearchTVOperation>>,
}
impl Step for PrepareSearchTV {
    type Input = SearchTVRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<SearchTVInput, SearchTVOperation>,
        >(
            &self.query,
            SearchTVInput {
                query: request.query,
                page: request.page,
            },
        ))
    }
}

struct SearchTVFlow {
    start: PrepareSearchTV,
    query: Arc<QueryStep<SearchTVInput, SearchTVOperation>>,
    complete: CompleteSearchTV,
}

impl SearchTVFlow {
    fn new(operation: SearchTVOperation) -> Result<Self, ValidationError> {
        let complete = CompleteSearchTV;
        let config = QueryStepConfig::new(
            "SearchTV",
            StepAnnotations::new("search-tv", "SearchTV", "Search TMDB for TV series."),
            operation,
            ConnectionRef::new("tmdb", CONNECTION_NAME),
            |input: &SearchTVInput| input.clone(),
            BTreeMap::from([("searched".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_search_tv_step(config)?);
        Ok(Self {
            start: PrepareSearchTV {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for SearchTVFlow {
    type StartInput = SearchTVRequest;

    fn flow_type(&self) -> &'static str {
        "RustTMDBSearchTV"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<SearchTVInput, SearchTVOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SearchTVFlow::new(client.search_tv())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("searchTV")?;
    let client = fixture.client()?;
    let result: TVPage = support::read_once(
        || SearchTVFlow::new(client.search_tv()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
