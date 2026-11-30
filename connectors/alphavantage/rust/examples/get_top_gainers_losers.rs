// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_alphavantage::{
    Client, GetTopGainersLosersOperation, MarketMoversInput, MarketMoversOutput,
    new_get_top_gainers_losers_step,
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
struct GetTopGainersLosersRequest {
    #[serde(default)]
    limit: i64,
}

// dex:group group-id:alphavantage group-label:"AlphaVantage"
// dex:explanation text:"Complete the Flow with the selected AlphaVantage result."
struct CompleteGetTopGainersLosers;

impl Step for CompleteGetTopGainersLosers {
    type Input = QueryResult<Option<MarketMoversOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:alphavantage group-label:"AlphaVantage"
// dex:explanation text:"Read the leading US market movers."
struct PrepareGetTopGainersLosers {
    query: Arc<QueryStep<MarketMoversInput, GetTopGainersLosersOperation>>,
}
impl Step for PrepareGetTopGainersLosers {
    type Input = GetTopGainersLosersRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let input = MarketMoversInput {
            limit: request.limit,
        };
        Ok(StepDecision::go_to::<
            QueryStep<MarketMoversInput, GetTopGainersLosersOperation>,
        >(&self.query, input))
    }
}

struct GetTopGainersLosersFlow {
    start: PrepareGetTopGainersLosers,
    query: Arc<QueryStep<MarketMoversInput, GetTopGainersLosersOperation>>,
    complete: CompleteGetTopGainersLosers,
}

impl GetTopGainersLosersFlow {
    fn new(operation: GetTopGainersLosersOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetTopGainersLosers;
        let config = QueryStepConfig::new(
            "GetTopGainersLosers",
            StepAnnotations::new(
                "alphavantage",
                "GetTopGainersLosers",
                "Read the leading US market movers.",
            ),
            operation,
            ConnectionRef::new("alphavantage", CONNECTION_NAME),
            |input: &MarketMoversInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_top_gainers_losers_step(config)?);
        Ok(Self {
            start: PrepareGetTopGainersLosers {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetTopGainersLosersFlow {
    type StartInput = GetTopGainersLosersRequest;

    fn flow_type(&self) -> &'static str {
        "RustAlphaVantageGetTopGainersLosers"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<MarketMoversInput, GetTopGainersLosersOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetTopGainersLosersFlow::new(
        client.get_top_gainers_losers(),
    )?)
}

#[test]
fn retries_and_returns_get_top_gainers_losers() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("getTopGainersLosers-found")?;
    let client = provider.client()?;
    let result: MarketMoversOutput = support::read_once(
        || GetTopGainersLosersFlow::new(client.get_top_gainers_losers()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
