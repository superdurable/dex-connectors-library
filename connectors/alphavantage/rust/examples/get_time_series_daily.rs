// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_alphavantage::{
    Client, DailySeriesOutput, GetTimeSeriesDailyOperation, StockInput,
    new_get_time_series_daily_step,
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
struct GetTimeSeriesDailyRequest {
    symbol: String,
}

// dex:group group-id:alphavantage group-label:"AlphaVantage"
// dex:explanation text:"Complete the Flow with the selected AlphaVantage result."
struct CompleteGetTimeSeriesDaily;

impl Step for CompleteGetTimeSeriesDaily {
    type Input = QueryResult<Option<DailySeriesOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:alphavantage group-label:"AlphaVantage"
// dex:explanation text:"Read compact daily prices for a ticker."
struct PrepareGetTimeSeriesDaily {
    query: Arc<QueryStep<StockInput, GetTimeSeriesDailyOperation>>,
}
impl Step for PrepareGetTimeSeriesDaily {
    type Input = GetTimeSeriesDailyRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let input = StockInput {
            symbol: request.symbol,
        };
        Ok(StepDecision::go_to::<
            QueryStep<StockInput, GetTimeSeriesDailyOperation>,
        >(&self.query, input))
    }
}

struct GetTimeSeriesDailyFlow {
    start: PrepareGetTimeSeriesDaily,
    query: Arc<QueryStep<StockInput, GetTimeSeriesDailyOperation>>,
    complete: CompleteGetTimeSeriesDaily,
}

impl GetTimeSeriesDailyFlow {
    fn new(operation: GetTimeSeriesDailyOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetTimeSeriesDaily;
        let config = QueryStepConfig::new(
            "GetTimeSeriesDaily",
            StepAnnotations::new(
                "alphavantage",
                "GetTimeSeriesDaily",
                "Read compact daily prices for a ticker.",
            ),
            operation,
            ConnectionRef::new("alphavantage", CONNECTION_NAME),
            |input: &StockInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_time_series_daily_step(config)?);
        Ok(Self {
            start: PrepareGetTimeSeriesDaily {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetTimeSeriesDailyFlow {
    type StartInput = GetTimeSeriesDailyRequest;

    fn flow_type(&self) -> &'static str {
        "RustAlphaVantageGetTimeSeriesDaily"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<StockInput, GetTimeSeriesDailyOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetTimeSeriesDailyFlow::new(client.get_time_series_daily())?)
}

#[test]
fn retries_and_returns_get_time_series_daily() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("getTimeSeriesDaily-found")?;
    let client = provider.client()?;
    let result: DailySeriesOutput = support::read_once(
        || GetTimeSeriesDailyFlow::new(client.get_time_series_daily()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
