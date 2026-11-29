// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_tmdb::{
    Client, PeoplePage, SearchPeopleInput, SearchPeopleOperation, new_search_people_step,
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

/// Start form for the TMDB searchPeople Flow.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
struct SearchPeopleRequest {
    query: String,
    #[serde(default)]
    page: i64,
}

// dex:group group-id:search-people group-label:"SearchPeople"
// dex:explanation text:"Complete the Flow with the selected TMDB result."
struct CompleteSearchPeople;

impl Step for CompleteSearchPeople {
    type Input = QueryResult<Option<PeoplePage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:tmdb group-label:"TMDB"
// dex:explanation text:"Map the caller's selection to the TMDB query."
struct PrepareSearchPeople {
    query: Arc<QueryStep<SearchPeopleInput, SearchPeopleOperation>>,
}
impl Step for PrepareSearchPeople {
    type Input = SearchPeopleRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<SearchPeopleInput, SearchPeopleOperation>,
        >(
            &self.query,
            SearchPeopleInput {
                query: request.query,
                page: request.page,
            },
        ))
    }
}

struct SearchPeopleFlow {
    start: PrepareSearchPeople,
    query: Arc<QueryStep<SearchPeopleInput, SearchPeopleOperation>>,
    complete: CompleteSearchPeople,
}

impl SearchPeopleFlow {
    fn new(operation: SearchPeopleOperation) -> Result<Self, ValidationError> {
        let complete = CompleteSearchPeople;
        let config = QueryStepConfig::new(
            "SearchPeople",
            StepAnnotations::new("search-people", "SearchPeople", "Search TMDB for people."),
            operation,
            ConnectionRef::new("tmdb", CONNECTION_NAME),
            |input: &SearchPeopleInput| input.clone(),
            BTreeMap::from([("searched".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_search_people_step(config)?);
        Ok(Self {
            start: PrepareSearchPeople {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for SearchPeopleFlow {
    type StartInput = SearchPeopleRequest;

    fn flow_type(&self) -> &'static str {
        "RustTMDBSearchPeople"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<SearchPeopleInput, SearchPeopleOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SearchPeopleFlow::new(client.search_people())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("searchPeople")?;
    let client = fixture.client()?;
    let result: PeoplePage = support::read_once(
        || SearchPeopleFlow::new(client.search_people()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
