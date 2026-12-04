// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_alphavantage::{
    Client, GetMarketStatusOperation, MarketStatusInput, MarketStatusOutput,
    new_get_market_status_step,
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
struct GetMarketStatusRequest {
    #[serde(default)]
    region: String,
}

// dex:group group-id:alphavantage group-label:"AlphaVantage"
// dex:explanation text:"Complete the Flow with the selected AlphaVantage result."
struct CompleteGetMarketStatus;

impl Step for CompleteGetMarketStatus {
    type Input = QueryResult<Option<MarketStatusOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:alphavantage group-label:"AlphaVantage"
// dex:explanation text:"Read trading venue status by region."
struct PrepareGetMarketStatus {
    query: Arc<QueryStep<MarketStatusInput, GetMarketStatusOperation>>,
}
impl Step for PrepareGetMarketStatus {
    type Input = GetMarketStatusRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let input = MarketStatusInput {
            region: request.region,
        };
        Ok(StepDecision::go_to::<
            QueryStep<MarketStatusInput, GetMarketStatusOperation>,
        >(&self.query, input))
    }
}

struct GetMarketStatusFlow {
    start: PrepareGetMarketStatus,
    query: Arc<QueryStep<MarketStatusInput, GetMarketStatusOperation>>,
    complete: CompleteGetMarketStatus,
}

impl GetMarketStatusFlow {
    fn new(operation: GetMarketStatusOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetMarketStatus;
        let config = QueryStepConfig::new(
            "GetMarketStatus",
            StepAnnotations::new(
                "alphavantage",
                "GetMarketStatus",
                "Read trading venue status by region.",
            ),
            operation,
            ConnectionRef::new("alphavantage", CONNECTION_NAME),
            |input: &MarketStatusInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_market_status_step(config)?);
        Ok(Self {
            start: PrepareGetMarketStatus {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetMarketStatusFlow {
    type StartInput = GetMarketStatusRequest;

    fn flow_type(&self) -> &'static str {
        "RustAlphaVantageGetMarketStatus"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<MarketStatusInput, GetMarketStatusOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetMarketStatusFlow::new(client.get_market_status())?)
}

#[test]
fn retries_and_returns_get_market_status() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("getMarketStatus-found")?;
    let client = provider.client()?;
    let result: MarketStatusOutput = support::read_once(
        || GetMarketStatusFlow::new(client.get_market_status()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
