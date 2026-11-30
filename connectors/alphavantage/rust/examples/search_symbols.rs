// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_alphavantage::{
    Client, SearchSymbolsOperation, SymbolSearchInput, SymbolSearchOutput, new_search_symbols_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "alphavantage";

/// Start input for the application bound to the connection.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct SearchSymbolsRequest {
    keywords: String,
}

// dex:group group-id:alphavantage group-label:"AlphaVantage"
// dex:explanation text:"Complete the Flow with the selected AlphaVantage result."
struct CompleteSearchSymbols;

impl Step for CompleteSearchSymbols {
    type Input = QueryResult<Option<SymbolSearchOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:alphavantage group-label:"AlphaVantage"
// dex:explanation text:"Search ticker symbols by keyword."
struct PrepareSearchSymbols {
    query: Arc<QueryStep<SymbolSearchInput, SearchSymbolsOperation>>,
}
impl Step for PrepareSearchSymbols {
    type Input = SearchSymbolsRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let input = SymbolSearchInput {
            keywords: request.keywords,
        };
        Ok(StepDecision::go_to::<
            QueryStep<SymbolSearchInput, SearchSymbolsOperation>,
        >(&self.query, input))
    }
}

struct SearchSymbolsFlow {
    start: PrepareSearchSymbols,
    query: Arc<QueryStep<SymbolSearchInput, SearchSymbolsOperation>>,
    complete: CompleteSearchSymbols,
}

impl SearchSymbolsFlow {
    fn new(operation: SearchSymbolsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteSearchSymbols;
        let config = QueryStepConfig::new(
            "SearchSymbols",
            StepAnnotations::new(
                "alphavantage",
                "SearchSymbols",
                "Search ticker symbols by keyword.",
            ),
            operation,
            ConnectionRef::new("alphavantage", CONNECTION_NAME),
            |input: &SymbolSearchInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_search_symbols_step(config)?);
        Ok(Self {
            start: PrepareSearchSymbols {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for SearchSymbolsFlow {
    type StartInput = SearchSymbolsRequest;

    fn flow_type(&self) -> &'static str {
        "RustAlphaVantageSearchSymbols"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<SymbolSearchInput, SearchSymbolsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SearchSymbolsFlow::new(client.search_symbols())?)
}

#[test]
fn retries_and_returns_search_symbols() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("searchSymbols-found")?;
    let client = provider.client()?;
    let result: SymbolSearchOutput = support::read_once(
        || SearchSymbolsFlow::new(client.search_symbols()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
